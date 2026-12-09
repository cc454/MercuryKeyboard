# Mercury 48 prototype v1.4 fabrication

This revision matches the [approved 48-key layout](../../hardware/layout.kle.json). Each archive contains Gerbers and drill files for one standalone board. Select the thickness for each piece when ordering.

| Part | Left | Right | Thickness |
| --- | --- | --- | --- |
| Logic PCB | [left-logic.zip](left-logic.zip) | [right-logic.zip](right-logic.zip) | 1.6 mm |
| Switch plate | [left-plate.zip](left-plate.zip) | [right-plate.zip](right-plate.zip) | 1.2 mm |
| Base | [left-base.zip](left-base.zip) | [right-base.zip](right-base.zip) | 1.2 mm |

If ordering diode assembly, use the BOM and bottom placement file for the matching logic PCB. Each set covers 24 diodes.

- Left logic PCB [BOM](left-logic-diode-bom.csv) · [Placement](left-logic-diode-placement.csv)
- Right logic PCB [BOM](right-logic-diode-bom.csv) · [Placement](right-logic-diode-placement.csv)

Check the bottom-side placement preview with the assembler. These exports are for the 48-key prototype. See the [hardware notes](../../hardware/README.md#verification-and-fabrication) for the checks already completed and the fit checks still pending.
