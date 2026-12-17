# Cambridge Audio Azur 640A V1 — replacement power amplifier board

<!-- github -->
[Русский](README.md) · **English** · [Project website](https://sssound13.github.io/Cambridge_640A_PowerAmp/en/) · [Documentation](#documentation)
<!-- /github -->

<!-- intro -->
**The amplifier passed its tests with the new board fitted.**

It started with a few leaky capacitors in my Cambridge. I ended up designing and building a whole new power amplifier board.

[Find a component](https://sssound13.github.io/Cambridge_640A_PowerAmp/doc/ibom.html) · [Fabrication files](https://github.com/SSSound13/Cambridge_640A_PowerAmp/releases/tag/pcb-51df3189)

<!-- cover -->
![Power amplifier board with eight filter capacitors in the centre](doc/images/board.jpg)

*These AI-edited illustrations contain inaccuracies. Use the assembly map to check component markings and positions.*

<!-- story -->
## Why replace the whole board?

Electrolyte had spread across the board and caused leakage currents. I could replace the capacitors easily enough. What worried me was the electrolyte that might still be hiding under other parts. Even if cleaning the board got the amp working again, the same fault could come back.

I drew the factory circuit **AP12707/6** in KiCad and copied the outline and mounting holes from the original **AP12708/6a** board. The heatsink dictated exactly where the Sanken SAP15 output modules had to go. The short input leads also limited how far I could move the connectors.

<!-- design -->
## What I changed

The original board had wire links on the back. I used four layers and routed most of the power rails and power ground on the inner two. That let me do away with the jumpers.

I fitted JST VH connectors for the transformer and speaker wiring. Next time I need to take the board out, I can just unplug those wires.

I also added three test points per channel. They give the meter probes a convenient place to connect when checking the bias on each half of the output stage.

<!-- calculations -->
## What the star ground calculations showed

Even a wide copper track has some resistance. As the capacitors charge, the current flowing along that track creates a small voltage across it. If the amplifier input shares that stretch of ground, some of that voltage appears at the input.

I gave these currents separate paths back to a single point. This is called a star ground.

The [early v6 calculations](https://github.com/SSSound13/Cambridge_640A_PowerAmp/blob/8b50969ccdb2c14b596d69ecaa82c7d5dde71d09/README.md?plain=1#L285-L296) show a clear difference around the input stage supply filters. At 1 A, the original layout gave 11.5 mV on the left and 21.8 mV on the right. The star layout gave 0.15 mV on each side, a reduction by a factor of **77 on the left and 145 on the right**.

The figures show the voltage change in millivolts per amp of current. Each pair gives the left channel first, then the right.

| Current path and affected circuit | Original, mV/A | Star ground v6, mV/A |
|---|---:|---:|
| Supply filters C66/C7 and C43/C33 → input ground | 11.5 / 21.8 | 0.15 / 0.15 |
| ±15 V decoupling → input ground | 6.9 / 18.7–19.6 | 0.15 / 0.15 |
| Half-wave rectifier current → input ground | 0.045 / 0.040 | 0 / 0 |
| Capacitor charging → input ground | 0.050 / 0.034 | 0 / 0 |
| Output stage decoupling → input ground | 0.023 / 0.031 | 0 / 0 |
| Supply filters → current source and cascode references | up to 20 / up to 12.3 | 0 / 0 |
| Coupling between left and right speaker returns | 0.008 | 0.0002 |

For the ±15 V supply, the model showed a **46-fold** reduction on the left and a **125–131-fold** reduction on the right. Coupling through the speaker returns fell by a factor of **40**. The calculated resistance of the speaker return on the v6 board was **1.55 mΩ**.

The model only accounted for copper resistance. Zero means the two circuits no longer shared a section of track. Other sources of interference still exist. I revised the layout later, so these figures can't tell us the noise level or channel separation of the finished amplifier.

<!-- build -->
## Assembly order

<img src="doc/images/assembly.jpg" width="300" alt="The board before fitting the eight large filter capacitors">

The eight empty circles in the centre are for the filter capacitors. Leave them until near the end so you can reach the smaller parts around them.

The guide takes you through 13 steps, from the small resistors and diodes to the output modules on the heatsink. The parts to fit at each step are shown in blue.

<!-- docs -->
## Documentation

**PCB 51df3189.** The fabrication ZIP, parts list and assembly maps belong to this revision. The current KiCad project has a different layout. The PDF guides and spreadsheet are in Russian.

1. **Fabrication** — [order specifications](KiCad%20Project/production/README.en.md) · [Gerbers and drill files, ZIP](https://sssound13.github.io/Cambridge_640A_PowerAmp/production/Cambridge_640A_PowerAmp_production.zip)
2. **Parts list** — [values, packages and part numbers, Excel](doc/BOM.xlsx)
3. **Assembly** — [13 steps, PDF](doc/Assembly.pdf) · [interactive map](https://sssound13.github.io/Cambridge_640A_PowerAmp/doc/ibom.html)
4. **Wiring** — [connectors and wire colours, pp. 36–39](https://sssound13.github.io/Cambridge_640A_PowerAmp/doc/Assembly.pdf#page=36)
5. **First power-up** — [checks and bias adjustment, PDF](doc/Verification.pdf)

Try entering **C47** in *Ref lookup* on the interactive map. It highlights the capacitor on the board. Tick *Placed* to keep track of fitted parts. Your progress is saved in this browser.

<!-- sources -->
## KiCad project

[Download PCB 51df3189 with libraries](https://sssound13.github.io/Cambridge_640A_PowerAmp/doc/KiCad-51df3189.zip) · [View the latest layout on GitHub](https://github.com/SSSound13/Cambridge_640A_PowerAmp/tree/main/KiCad%20Project) · [Download the latest project with libraries](https://sssound13.github.io/Cambridge_640A_PowerAmp/KiCad-main.zip)

Extract the archive and open `640A_PowerAmp.kicad_pro` in KiCad 10.
