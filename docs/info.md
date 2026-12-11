## How it works

This accelerator takes a small stream of pixel–weight pairs and produces spikes. It shares one multiply–accumulate unit across all taps and one leaky integrate-and-fire datapath across four neurons. Each neuron keeps its own membrane state between updates. A 2 × 2 max pool reduces four spike bits to one.

![Datapath from the shared MAC through the neurons and spike pool](architecture.png)

### Convolution and temporal state

Send nine pixel–weight pairs per 3 × 3 window in raster order. The host supplies the pixels and weights for each tap. The multiplier treats each pixel as unsigned (0 to 7) and each weight as 4-bit two’s complement (−8 to +7). The 7-bit signed product feeds a signed 16-bit accumulator. The window sum ranges from −504 to +441.

Send four windows in top-left, top-right, bottom-left, bottom-right order to complete one 2 × 2 spatial block and one time step. For later time steps, repeat that order for the same block so that each position retains its own history. The host constructs spatial windows and handles any padding or boundaries.

For the neuron at the current position, let V be its prior membrane value and S the signed window sum. Compute T = floor(V / 2) + S. If T is at least 64, emit a spike and store zero. Otherwise, emit zero and store max(0, T). The membrane is always 0–63. Leak occurs once per accepted window for the addressed neuron. Clock cycles with no completed window leave its state intact.

Pooling takes the maximum of the four spike bits for the current time step. An OR gate implements this maximum. Pulse outputs indicate when a new neuron result or pool result is ready. A spike result itself is held until the next neuron result.

### Result and timing

| Pin | Function |
| --- | --- |
| ui_in[2:0] | Unsigned pixel, least significant bit on ui_in[0] |
| ui_in[6:3] | Signed weight, sign on ui_in[6] |
| ui_in[7] | Input valid |
| uo_out[7:0] | Selected result bits 7:0 |
| uio[0] | Selected result bit 8, output |
| uio[1] | NEURON_DONE, active-high one-clock output |
| uio[2] | POOL_DONE, active-high one-clock output |
| uio[3] | Read select, input, 0 for neuron, 1 for pool |
| uio[7:4] | Unused, output drivers disabled |
| clk | Rising-edge clock |
| rst_n | Active-low synchronous reset |
| ena | Project select, gates acceptance of new inputs |

The bidirectional output-enable value is 0x07. Read select can change between clocks. The latest result of each type is retained independently.

| Read select | Bit 8 | Bits 7:6 | Bits 5:1 | Bit 0 |
| --- | --- | --- | --- | --- |
| 0 | Last spike | 0 | Membrane bits 5:1 | Membrane bit 0 |
| 1 | 0 | 0 | 0 | Last pooled spike |

If the ninth pair is accepted on edge n, the internal convolution sum becomes ready at n+1. The spike and membrane update and NEURON_DONE pulses at n+2. For the fourth neuron, POOL_DONE pulses at n+3. A new pair can arrive on every rising edge, including those edges. Valid gaps can appear anywhere in the input stream. A reset edge clears partial windows, state, pending pulses and both results.

## How to test

1. Select the project on the Tiny Tapeout demo board, set read select to 0 and configure the controller to drive uio[3] and read uio[2:0]. Set input valid low. Clock once with rst_n low, then raise rst_n.
2. Enter pixel 7 and weight +7. The input byte is 0xBF with valid high. Clock nine times. Then make valid low and clock twice. NEURON_DONE pulses on the second extra edge. The result is 0x100 (spike 1, membrane 0).
3. Clock in three more windows of zeros, nine valid clocks per window. With manual stepping, set valid low for the two extra edges after each window so no extra pairs are accepted. After the fourth NEURON_DONE, clock once more with valid low. POOL_DONE pulses. Set read select high to read 0x001.
4. To see temporal integration, start with a reset and drive neuron 0’s first window with products 49, 10, 1 and six zeros. It stores 60 with no spike. Finish the other three positions with zero windows. On the next time step, send neuron 0 products 28, 6 and seven zeros. The leaked 30 plus 34 reaches exactly 64, so it spikes and resets its membrane.

Use an external GPIO reader, the board controller or a logic analyzer for the binary result and strobes. Input and output bit names follow the Tiny Tapeout pinout.

## External hardware

The Tiny Tapeout demo board supplies the project clock and inputs. The three bidirectional signals marked as outputs can be observed with the board controller or a logic analyzer.
