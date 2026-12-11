# Wokwi gate-level schematic

Open the [Tiny Tapeout Wokwi template](https://wokwi.com/projects/354858054593504257). In its `diagram.json` tab, replace the complete contents with the [raw SNN JSON](https://raw.githubusercontent.com/SongCY96/ttgf26g-basic-snn/main/wokwi/diagram.json). Save a copy under your Wokwi account to give it its own project URL. The schematic uses Wokwi's native gates and flip-flops, generated from the same RTL as the GF180 build. Internal wires are hidden for readability.

1. Start the simulator in manual Step mode. With Reset left, press **Step** once. Set Reset right and keep Enable right.
2. Keep Read source left for neuron mode. Turn DIP switches **1–6 and 8** on, with **7 off**. This sends pixel 7 and weight +7. Press **Step** nine times, turn DIP 8 off, and press **Step** twice. The blue NEURON_DONE LED and the leftmost green bit-8 LED light up. The green LEDs read **100000000**, which means one spike and a membrane reset to zero.
3. To check pooling, send three all-zero windows. For each, set DIP switches 1–7 off, turn switch 8 on for nine presses, then press twice with DIP 8 off. After the fourth blue pulse, press once more with DIP 8 off. The yellow POOL_DONE LED lights. Set Read source right to see **000000001**.
4. After the basic check, try the [temporal integration example](../docs/info.md#how-to-test). DIP 1–3 encode the pixel least significant bit first. DIP 4–7 encode the signed weight least significant bit first, with DIP 7 the sign bit.

The nine green result LEDs are ordered bit 8 at left through bit 0 at right. Blue is neuron completion and yellow is pool completion. Read source switches the displayed word. The board-level bidirectional output enables are checked in the RTL and GF180 gate-level tests.

The gate and flip-flop connections in this exact JSON were converted back to Verilog for both cocotb tests. That test checks the result and status outputs against the Python model.
