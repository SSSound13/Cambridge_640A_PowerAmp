# Cambridge Audio Azur 640A V1 — replacement power amplifier board

<!-- github -->
[Русский](README.md) · **English** · [Project website](https://sssound13.github.io/Cambridge_640A_PowerAmp/en/) · [Documentation](#documentation)
<!-- /github -->

<!-- intro -->
**The board is built and has passed testing.**

When the capacitors in my Azur 640A leaked, I decided to build a replacement power amplifier board. I kept the original output stage circuit, the Sanken SAP15 modules and the chassis.

[Interactive assembly map](https://sssound13.github.io/Cambridge_640A_PowerAmp/doc/ibom.html) · [Fabrication package](https://github.com/SSSound13/Cambridge_640A_PowerAmp/releases/tag/pcb-51df3189)

<!-- cover -->
![Replacement power amplifier board with eight filter capacitors in the centre](doc/images/board.jpg)

*These illustrations are based on photographs and were edited with AI. Use the assembly map to check markings and component locations.*

<!-- story -->
## Why I replaced the board

Electrolyte had spread across the board and caused leakage currents. I could have replaced the capacitors and cleaned the board. But even if the amplifier worked again, how could I be sure there was no electrolyte left under the components? I didn't want to take it apart again for the same fault.

I recreated the factory schematic **AP12707/6** in KiCad. The original PCB **AP12708/6a** gave me the outline, mounting holes and output module positions. There was little room for manoeuvre. The transistors had to line up with the heatsink and the original wiring had to reach the connectors.

<!-- design -->
## What changed and why

**Four layers replace the wire links.** Some connections on the back of the factory board used jumper wires. I moved them into the copper and used the inner layers for power rails and return paths. Plated component holes carry connections between layers.

**Plugs for the power wiring.** I used JST VH connectors for the transformer and speaker output harnesses so I can unplug them the next time I need to remove the board. A separate drawing shows pin numbers and wire colours.

**Six test points.** Three probe pads on each half of the board make it easier to check both halves of each output stage and compare the channels after warm-up.

<!-- build -->
## From the first components to testing

<img src="doc/images/assembly.jpg" width="300" alt="The replacement board partway through assembly, before fitting the large capacitors">

At this stage you can see how much space the eight filter capacitors take up in the centre. Fit them too early and the smaller parts around them are hard to reach. I split the build into 13 steps, starting with low-profile resistors and diodes and finishing with the output modules on the heatsink.

Each step has its own drawing. Only the parts needed at that stage are highlighted, so it's easier to spot a missing resistor while there's still room to solder it in.

I installed the completed board in the amplifier. **It passed testing.** The power-up guide below lists the reference values for initial checks and bias adjustment.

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
## KiCad sources

[Release 51df3189](https://github.com/SSSound13/Cambridge_640A_PowerAmp/releases/tag/pcb-51df3189) · [Current project on GitHub](https://github.com/SSSound13/Cambridge_640A_PowerAmp/tree/main/KiCad%20Project) · [Download current project with libraries](https://sssound13.github.io/Cambridge_640A_PowerAmp/KiCad-main.zip)

Open `640A_PowerAmp.kicad_pro` in KiCad 10. Choose the sources from release 51df3189 to match the published assembly maps.
