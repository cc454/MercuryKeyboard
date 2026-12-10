# Mercury 48 prototype v1.9 fabrication

The lower straight wall of each battery bay extends 0.50 mm, giving 10.19 mm between the straight walls. The lower bays keep their 47.00 mm left and 47.175 mm right lengths. Each straight lower opening has a minimum 10.70 mm margin to the logic board perimeter. The merged switch-post reliefs reach about 7.10 mm from the perimeter.

The left H5 and right H4 standoff holes align across the logic PCB, switch plate, and base. The edge of each logic-board hole sits 2.2925 mm from either facing bay wall. D10 and D29 move 0.50 mm toward lower X to clear the holes.

| Part | Left | Right | Thickness |
| --- | --- | --- | --- |
| Logic PCB | [left-logic.zip](left-logic.zip) | [right-logic.zip](right-logic.zip) | 1.6 mm |
| Switch plate | [left-plate.zip](left-plate.zip) | [right-plate.zip](right-plate.zip) | 1.2 mm |
| Base | [left-base.zip](left-base.zip) | [right-base.zip](right-base.zip) | 1.2 mm |

Before fitting SW8 on the left and SW31 on the right, clip the plastic side locating peg on the right as seen from the key side (+X in KiCad). Confirm battery and USB-C plug fit with your chosen parts. [Hardware and assembly notes](../../hardware/README.md#switch-and-mounting-hardware)

Each half uses 24 bottom-side diodes. Use the v1.9 placement files for this revision. The [complete bill of materials](../../hardware/BOM.md) covers the rest of the build.

- Left logic PCB [BOM](../prototype-v1.4/left-logic-diode-bom.csv) · [Placement](left-logic-diode-placement.csv)
- Right logic PCB [BOM](../prototype-v1.4/right-logic-diode-bom.csv) · [Placement](right-logic-diode-placement.csv)
