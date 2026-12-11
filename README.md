# Basic SNN Hardware Accelerator

A Tiny Tapeout GF26g project with a streamed 3 × 3 convolution, four leaky integrate-and-fire neurons, and 2 × 2 spike max pooling. It fits one GF180 tile and targets a 20 MHz clock. A shared signed multiplier, accumulator and neuron update datapath process the full stream.

![SNN architecture](docs/architecture.png)

The host supplies one 3-bit unsigned pixel and one signed 4-bit kernel weight per valid clock. Nine pairs update one neuron. Four spatially ordered windows form one time step. Each neuron remembers its own membrane charge across time steps.

- [Architecture, pinout, timing and demo-board procedure](docs/info.md)
- [Verilog source](src/)
- [Python reference model and cocotb tests](test/)
- [Wokwi circuit JSON and switch guide](wokwi/)
- [GF180 timing, area, power and physical verification](docs/implementation.md)
- [GitHub Actions](https://github.com/SongCY96/ttgf26g-basic-snn/actions)
- [GF180 layout viewer](https://songcy96.github.io/ttgf26g-basic-snn/)

The project uses the [official GF180 Verilog template](https://github.com/TinyTapeout/ttgf-verilog-template/tree/e0d770f2c5683019858465324f6a4c36e94504db) with the [TTGF26g action release](https://github.com/TinyTapeout/tt-gds-action/releases/tag/ttgf26g). Board pins follow the [Tiny Tapeout pinout](https://tinytapeout.com/specs/pinouts/).
