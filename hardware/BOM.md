# Mercury 48 v1.17 bill of materials

Quantities cover one complete wireless keyboard.

| Qty | Part | Specification |
| ---: | --- | --- |
| 2 | Logic PCBs | 1.60 mm, one left and one right |
| 2 | Switch plates | 1.20 mm, one left and one right |
| 2 | Base plates | 1.20 mm, one left and one right |
| 48 | Switches | Kailh Choc V1 (PG1350), soldered directly to the logic PCBs |
| 48 | Keycaps | Blank black 1u caps for Choc V1 stems |
| 48 | Diodes | 1N4148W, SOD-123, 24 per half |
| 2 | Controllers | nice!nano v2-compatible nRF52840, one per half |
| 4 | Controller header strips | Ten pins per strip, two strips per controller |
| 2 | Reset switches | YD-3414, one per half |
| 2 | Battery power switches | TRU COMPONENTS 1386941 YSS-1203, 2 mm actuator, one per half. [Conrad item 1565760](https://www.conrad.ch/de/p/tru-components-1386941-yss-1203-schiebeschalter-6-v-dc-0-3-a-2-x-aus-ein-1-st-1565760.html) |
| 2 | Batteries | Protected 1S LiPo, one per half. Check the wrapped pack and wire exit against the bay dimensions. |
| 16 | Standoffs | M2, 7 mm long, body up to 3.5 mm diameter |
| 32 | Screws | M2, two per standoff. Check screw length against the chosen standoffs. |

The board archives and diode assembly files are in the [v1.17 fabrication folder](../fabrication/prototype-v1.17/). The two logic PCBs can be ordered individually or as one top-to-top breakaway panel. See the [hardware notes](README.md#switch-and-mounting-hardware) for switch prep, battery fit, and controller clearance.

Use the placement file matching the archive being ordered. Individual boards retain the v1.15 diode positions and bottom-layer 180° rotation. The panel has a combined 48-diode BOM and placement file, with the right half rotated 180° as a whole (its diode CSV rotations become 0°). Separate before installing the rear switches, controllers, and batteries. Parts and quantities are unchanged.
