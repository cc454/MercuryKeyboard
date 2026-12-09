# Mercury 48 prototype v1.5 fabrication

This revision widens the logic PCB battery bays to 9.69 mm and places the modeled USB-C ends of the nice!nano footprints flush with the outside PCB edges. It uses the approved 48-key layout and the v1.4 switch plates and bases.

| Part | Left | Right | Thickness |
| --- | --- | --- | --- |
| Logic PCB | [left-logic.zip](left-logic.zip) | [right-logic.zip](right-logic.zip) | 1.6 mm |
| Switch plate | [left-plate.zip](../prototype-v1.4/left-plate.zip) | [right-plate.zip](../prototype-v1.4/right-plate.zip) | 1.2 mm |
| Base | [left-base.zip](../prototype-v1.4/left-base.zip) | [right-base.zip](../prototype-v1.4/right-base.zip) | 1.2 mm |

Five center-post reliefs on the left and six on the right are cut as part of the battery bay by the Edge.Cuts routing profile. The other switch locating holes are specified in the non-plated drill files.

The diode parts and positions carry over from v1.4. Each assembly set covers 24 diodes on the bottom side.

- Left logic PCB [BOM](../prototype-v1.4/left-logic-diode-bom.csv) · [Placement](../prototype-v1.4/left-logic-diode-placement.csv)
- Right logic PCB [BOM](../prototype-v1.4/right-logic-diode-bom.csv) · [Placement](../prototype-v1.4/right-logic-diode-placement.csv)

Check the bottom-side placement preview with the assembler. See the [hardware notes](../../hardware/README.md#verification-and-fabrication) for KiCad verification and physical fit checks.
