"""Pin-level checks for RTL, GF180 gates, and the Wokwi netlist."""

import random

import cocotb
from cocotb.triggers import Timer

from reference_model import StreamReference


class Bench:
    def __init__(self, dut):
        self.dut = dut
        self.model = StreamReference()
        self.accepted = self.neurons = self.pools = 0

    async def step(self, pixel=0, weight=0, valid=False, ena=True, reset=False):
        dut = self.dut
        dut.clk.value = 0
        dut.rst_n.value = int(not reset)
        dut.ena.value = int(ena)
        dut.ui_in.value = (int(valid) << 7) | ((weight & 15) << 3) | pixel
        # Toggle unused inputs too. Bit 3 alone selects the observable result.
        unused_io = (self.model.edge * 73) & 0xF7
        dut.uio_in.value = unused_io
        await Timer(25, unit="ns")
        dut.clk.value = 1
        expected = self.model.step(pixel, weight, valid, ena, reset)
        self.accepted += int(valid and ena and not reset)
        self.neurons += int(expected[2])
        self.pools += int(expected[3])

        for select, word in enumerate(expected[:2]):
            dut.uio_in.value = unused_io | (select << 3)
            await Timer(12, unit="ns")
            observed_uo = int(dut.uo_out.value)
            observed_uio = int(dut.uio_out.value)
            assert int(dut.uio_oe.value) == 7
            assert observed_uo == (word & 255), (self.model.edge, select, observed_uo, word)
            assert observed_uio == (
                (word >> 8) | (expected[2] << 1) | (expected[3] << 2)
            ), (self.model.edge, select, observed_uio, expected)

        await Timer(1, unit="ns")
        return expected

    async def window(self, pairs, word, pool=None):
        taps = pairs + [(0, 0)] * (9 - len(pairs))
        assert len(taps) == 9
        for pixel, weight in taps:
            assert not (await self.step(pixel, weight, valid=True))[2]
        assert not (await self.step())[2]
        assert await self.step() == (word, self.model.pool_word, True, False)
        result = await self.step()
        assert result[2:] == (False, pool is not None)
        if pool is not None:
            assert result[1] == pool


@cocotb.test()
async def temporal_state_and_spike_pooling(dut):
    bench = Bench(dut)
    await bench.step(reset=True, valid=True, pixel=7, weight=7)

    # Neuron 0 stores 60. Negative, zero and sub-threshold currents feed 1–3.
    await bench.window([(7, 7), (2, 5), (1, 1)], 60)
    await bench.window([(7, -8)] * 9, 0)
    await bench.window([(0, -8)] * 9, 0)
    await bench.window([(7, 4)], 28, pool=0)

    # An idle gap consumes no temporal steps. 60/2 + 34 hits threshold exactly.
    for _ in range(13):
        await bench.step(7, 7, valid=False)
    await bench.window([(7, 4), (3, 2)], 256)
    await bench.window([(7, 7)] * 9, 256)
    await bench.window([(7, 7), (7, 2)], 63)
    await bench.window([], 14, pool=1)

    # Firing resets the membrane. Pooling also reports a late-position spike.
    await bench.window([(7, 4), (3, 2)], 34)
    await bench.window([], 0)
    await bench.window([(7, -8)], 0)
    await bench.window([(7, 7)] * 9, 256, pool=1)


@cocotb.test()
async def consecutive_windows_and_reset(dut):
    bench = Bench(dut)
    rng = random.Random(2606)
    await bench.step(reset=True)
    for pixel in range(8):
        for weight in range(-8, 8):
            await bench.step(pixel, weight, valid=True)
    for i in range(2048):
        await bench.step(
            rng.randrange(8), rng.randrange(-8, 8),
            valid=rng.random() < 0.8, ena=rng.random() < 0.93,
            reset=i in {23, 77, 183, 521, 1079},
        )
    for _ in range(3):
        await bench.step()
    dut._log.info(
        "Checked %d accepted samples, %d neuron events, %d pool events",
        bench.accepted, bench.neurons, bench.pools,
    )
    assert bench.neurons >= 170 and bench.pools >= 40

    # Reset with the ninth product in flight, then with a pending pool result.
    await bench.step(reset=True)
    for _ in range(9):
        await bench.step(7, 7, valid=True)
    assert await bench.step(reset=True) == (0, 0, False, False)
    for _ in range(3):
        assert await bench.step() == (0, 0, False, False)
    for _ in range(36):
        await bench.step(7, 7, valid=True)
    await bench.step()
    assert (await bench.step())[2:] == (True, False)
    assert await bench.step(reset=True) == (0, 0, False, False)
    assert await bench.step() == (0, 0, False, False)
