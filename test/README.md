# Simulation

With Icarus Verilog and Python installed, run the same RTL checks as GitHub Actions.

```sh
python -m pip install -r test/requirements.txt
cd test
make
python -m cocotb_tools.check_results results.xml
```

Open `tb.fst` in GTKWave or Surfer to see the clock, accepted inputs, registered product, signed accumulator, completed window sum, neuron index, integrated potential, spike, membrane, output selector and completion signals. Select signed decimal for signed arithmetic signals.

The cocotb suite compares both result selections and every status bit against the Python reference on each tested clock. Directed cases cover positive, negative and zero convolution, the exact firing threshold, leak across time steps, four independent membrane states and both pool values. A seeded stream covers all 128 pixel–weight codes, randomized valid gaps, enable gating, back-to-back windows, and reset during both accumulation and pending pool output.
