# Mercury 48 wireless prototype

The approved layout is available as a [Keyboard Layout Editor JSON file](layout.kle.json) and an [SVG preview](layout.svg). Each half has three rows of seven keys and three thumb keys at a 19.05 mm pitch. The home row steps ¼u right from the top row, and the bottom row steps ½u left from home. Prototype v1.7 insets the outer profile of each plate and base by 1.60 mm and each logic board by 0.80 mm relative to v1.6. At the approved key spacing, the gap between the plate edges is about 3.30 mm. Switch centers across the gap are one pitch apart in every row.

Open the `.kicad_pro` file for the part you want to edit. Each project loads its local footprint libraries.

| Part | Left KiCad project | Right KiCad project | Thickness |
| --- | --- | --- | --- |
| Logic | [left-logic](left-logic.kicad_pro) | [right-logic](right-logic.kicad_pro) | 1.6 mm |
| Switch plate | [left-plate](left-plate.kicad_pro) | [right-plate](right-plate.kicad_pro) | 1.2 mm |
| Base | [left-base](left-base.kicad_pro) | [right-base](right-base.kicad_pro) | 1.2 mm |

Each piece has its own closed manufacturing outline and drill set. The logic boards have independently routed matrices. In v1.8, both controllers face the rear. The USB-C face defined by the controller footprint is flush with the existing rear edge of each logic PCB. Check plug clearance with the actual clone when sizing the case openings. Both reset switches move 0.80 mm farther inward relative to v1.6 to clear the trimmed outline.

## Switch and mounting hardware

- Use 48 Kailh Choc V1 (PG1350) switches. The pads retain Mercury's original Choc coordinates and 1.5 mm plated switch drills. Solder switches directly or fit optional Mill-Max sockets as described in the original build guide. The unused MX and Alps drills were removed from the new footprint because the legacy combination footprint put several drills through one another. [Original switch assembly](../legacy/mercury-42/docs/build_guide.md#switches)
- Before fitting SW8 (left) and SW31 (right), clip the plastic side locating peg on the right when viewed from the key side (+X in KiCad). Cut it flush with the housing so the switch seats flat. Keep the center post, the other locating peg, and both electrical pins. The PCB omits the drill for the clipped peg.
- KiCad’s 3D Viewer uses the bundled Choc V1 STEP models, including a variant that shows the clipped peg on SW8 and SW31. The original model is from KiSwitch and is distributed under the MIT license. [Model source](https://github.com/kiswitch/kiswitch/blob/aefcf65038d48d2666ff14530d482be3c350fa6e/library/3dmodels/3d-library.3dshapes/SW_Kailh_Choc_V1.stp) · [Model license](models/KiSwitch-LICENSE.txt)
- Each half has eight aligned M2 standoff positions in the center-support layout. In v1.8, left H3 moves to (26.00, 9.525) mm on all three boards to clear the rear-facing controller. Two supports sit near the rear, two within the main key field, two near the lower row, and two at the thumb cluster. In v1.9 the support between the battery bays moves to Y = 21.9425 mm across all three boards. Left H5 and right H4 now each have 2.2925 mm from the edge of the logic-board hole to either facing bay wall. The plate and base have 2.3 mm non-plated M2 clearance holes. The logic board uses 3.8 mm non-plated pass-through holes for the original style of standoff body, up to 3.5 mm diameter. Use the original 7 mm Choc standoff height as the prototype starting point. [Original bill of materials](../legacy/mercury-42/docs/bill_of_materials.md)
- The battery bays are 10.19 mm wide between the straight walls. The lower openings are 47.00 mm long on the left and 47.175 mm on the right. Their straight battery openings are 10.70 mm from the outer logic PCB edge at the closest point. The integrated Ø4 mm switch-post reliefs extend to within about 7.10 mm of that edge. Each lower bay merges with two switch-post holes through rounded transitions. The upper bays retain their five integrated switch-post reliefs. Six adjacent Choc terminal pads have a 1.80 mm minor dimension and retain the Ø1.50 mm plated bore for optional Mill-Max sockets.
- Use one protected 1S LiPo per half. Connect its positive lead to VBAT and its negative lead to GND on either local pad pair. Both pairs on a half share VBAT and GND and connect to that half’s controller. The halves have independent battery circuits and charge through their respective USB-C ports. Measure the wrapped pack, protection board, and wire exit before ordering. A pack measuring 10.00 mm across has 0.19 mm total nominal side clearance before milling and pack tolerances.
- The controller footprint follows Mercury's overmount pin geometry and the published nice!nano v2 pinout. Compare the actual clone's B+, GND, RESET, P0.08, connector body, and antenna position before soldering. Fit the switch pins or sockets and the controller together before choosing the shortest practical header stack. [nice!nano v2 pinout](https://nicekeyboards.com/docs/nice-nano/pinout-schematic) · [Original controller mounting](../legacy/mercury-42/docs/build_guide.md#controller-board-header-pins)

## Matrix for ZMK

Each half has a 3 × 8 matrix, including the electrical thumb column. Switch pad 2 connects to the column, and the diode cathode connects to the row. Use `col2row` scanning. Number the columns independently on each half, then use the matrix map to join the 48 returned positions in ZMK. The left half is the planned central and the right half is the peripheral. This is the hardware map for a future 48-key ZMK configuration.

| Matrix line | Left GPIO | Right GPIO |
| --- | --- | --- |
| ROW0 | P0.22 | P0.11 |
| ROW1 | P0.20 | P1.00 |
| ROW2 | P0.17 | P0.24 |
| COL0 | P0.08 | P0.31 |
| COL1 | P0.31 | P0.29 |
| COL2 | P0.29 | P0.02 |
| COL3 | P0.02 | P1.15 |
| COL4 | P1.15 | P1.13 |
| COL5 | P1.13 | P1.11 |
| COL6 | P1.11 | P0.08 |
| COL7 (thumb) | P0.06 | P0.06 |

[matrix.csv](matrix.csv) gives the switch and diode references, matrix addresses, and KiCad coordinates in millimeters. Physical row and index columns are zero-based.

## Verification and fabrication

KiCad 9.0.2 ERC passed both schematics. DRC passed all six boards, with no open nets or schematic-to-board mismatches on the logic boards. CAD checks confirmed the eight mounting holes across each stack, the 24 switch positions per half, and the lower battery bay edge clearance. Verify the fit on real milled parts, since router tolerances and the actual clone can affect assembly. There has been no physical assembly or wireless test.

[Prototype v1.9 fabrication files](../fabrication/prototype-v1.9/) link to one Gerber and drill archive per piece. Select the thickness from the table above when ordering. The separate BOM and bottom placement files cover the 24 diodes on each logic half. They use KiCad's unmirrored X coordinates and should be checked against the assembler's bottom-side preview. The [original 42-key fabrication files](../legacy/mercury-42/pcb/v1.2/) are in the archive.
