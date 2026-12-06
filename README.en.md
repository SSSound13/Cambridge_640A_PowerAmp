# Cambridge Audio Azur 640A — replacement main board

**[Download fabrication files (ZIP)](https://sssound13.github.io/Cambridge_640A_PowerAmp/production/Cambridge_640A_PowerAmp_production.zip)**

Gerber X2 and Excellon drill files for the previous board revision.

[Русский](README.md) · **English** · [Project website](https://SSSound13.github.io/Cambridge_640A_PowerAmp/en/)

## Why I made a new board

The electrolytic capacitors in my Cambridge Azur 640A leaked. The electrolyte got onto the main board and caused leakage currents. I could replace the capacitors and clean the board, but even if the amplifier worked again, I would still be wondering where else the electrolyte had reached and what might fail later. That was why I decided to make a replacement board.

I used the factory schematic as a starting point, drew the circuit in KiCad, routed the four layers and prepared the fabrication files. I also put together placement drawings and wiring guides for assembly. They are collected below with the board files.

Current revision for the **Cambridge 640A V1**, based on factory schematic AP12707/6 and PCB AP12708/6a. The amplifier topology and Sanken SAP15 output modules are retained.

## Status

**6 December 2026.** I have assembled the board and it has passed its first tests. I plan to test the amplifier with loudspeakers within the next two weeks.

## Documentation

- [Assembly (PDF, Russian)](doc/Assembly.pdf) — assembly sequence, component maps, connectors and wiring.
- [Verification (PDF, Russian)](doc/Verification.pdf) — checks before powering up, measurements and bias adjustment.
- [BOM (Excel, Russian)](doc/BOM.xlsx) — component list.

[Open the main KiCad project](KiCad%20Project/640A_PowerAmp.kicad_pro) · [Fabrication specifications](KiCad%20Project/production/README.en.md).
