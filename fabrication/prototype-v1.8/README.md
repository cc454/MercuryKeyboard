# Mercury 48 prototype v1.8 fabrication

Both nice!nano v2-compatible controllers face the rear, with the USB-C face at the existing logic PCB edge in CAD. Left standoff H3 moves across the logic board, switch plate, and base. This revision reuses the v1.7 right plate and base.

| Part | Left | Right | Thickness |
| --- | --- | --- | --- |
| Logic PCB | [left-logic.zip](left-logic.zip) | [right-logic.zip](right-logic.zip) | 1.6 mm |
| Switch plate | [left-plate.zip](left-plate.zip) | [right plate, v1.7](../prototype-v1.7/right-plate.zip) | 1.2 mm |
| Base | [left-base.zip](left-base.zip) | [right base, v1.7](../prototype-v1.7/right-base.zip) | 1.2 mm |

Before fitting SW8 on the left and SW31 on the right, clip the plastic side locating peg on the right as seen from the key side (+X in KiCad). Each logic board omits that peg’s drill. Check that the USB-C plug seats fully with your controller clone before finalizing the case openings. [Hardware and assembly notes](../../hardware/README.md#switch-and-mounting-hardware)

Each half uses 24 bottom-side diodes. Use the following BOM and placement files for diode assembly.

- Left logic PCB [BOM](../prototype-v1.4/left-logic-diode-bom.csv) · [Placement](../prototype-v1.7/left-logic-diode-placement.csv)
- Right logic PCB [BOM](../prototype-v1.4/right-logic-diode-bom.csv) · [Placement](../prototype-v1.4/right-logic-diode-placement.csv)
