# GF180 implementation

The design uses one 1 × 1 tile, the GF180MCU D 7-track cell library and a 50 ns clock period. The figures below are from a local run of LibreLane 3.0.14 using the Tiny Tapeout GF180 configuration and extracted post-route parasitics.

| Metric | Result |
| --- | ---: |
| Macro dimensions | 346.64 × 160.72 µm |
| Macro area | 55,712 µm² |
| Yosys-mapped standard cells | 482 |
| Yosys-mapped cell area | 11,985.792 µm² |
| Placed cells before filler insertion | 970 |
| Placed cell area before filler insertion | 17,328.9 µm² |
| Core utilization before filler insertion | 33.35% |
| Worst setup slack | +23.101 ns |
| Worst hold slack | +0.394 ns |
| Worst register-to-register setup slack | +28.847 ns |
| Nominal vectorless power at 3.3 V, 25 °C and 20 MHz | 1.061 mW |
| Setup, hold, slew, fanout and capacitance violations | 0 |
| Detailed-route DRC, Magic DRC, Netgen LVS and routing antenna violations | 0 |

The placed count includes tap, endcap, tie and clock-tree cells. Across the extracted corners, the lowest-slack path runs from project enable to bit 5 of the product register at the slow 125 °C, 3.0 V corner. The data arrival time is 29.091 ns including the default 10 ns external input allowance, or about 19.09 ns through the macro to the register input. The power figure uses assumed switching activity and excludes board power.

## Area, timing and activity

A single signed multiplier, accumulator and neuron datapath serve all four positions. Each membrane stores six bits and leaks with a right shift. Pooling four one-bit spikes uses a running OR. The product and completed convolution sum are registered separately, which breaks the multiplier and neuron update into separate stages. Input operand isolation and valid-qualified register updates reduce datapath switching on idle cycles.

The first route exceeded the 0.2 pF capacitance and fanout limits at the clock root. A 22 µm buffer-spacing target inserted intermediate branches, reducing root fanout from 16 to 2 and its worst-corner extracted capacitance from 0.2237 pF to 0.0306 pF. The rerun kept the original electrical checks and timing constraints.

## Verification files

The official GitHub Actions run publishes a synthesis report, LibreLane metrics, extracted timing and power reports, precheck results, and the GDSII layout. The `GDS_logs` artifact contains the tool output. The `tt_submission` artifact contains the fabrication-format design package. [GDS workflow](https://github.com/SongCY96/ttgf26g-basic-snn/actions/workflows/gds.yaml)
