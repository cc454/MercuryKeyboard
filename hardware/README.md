# Mercury 48 wireless prototype

The approved layout is available as a [Keyboard Layout Editor JSON file](layout.kle.json) and an [SVG preview](layout.svg). Each half has three rows of seven keys and three thumb keys at a 19.05 mm pitch. The home row steps ¼u right from the top row, and the bottom row steps ½u left from home. The joined plate profile is about 278 mm wide with a nominal 0.10 mm stepped seam. Switch centers across the seam are one pitch apart in every row.

Open the `.kicad_pro` file for the part you want to edit. Each project loads its local footprint libraries.

| Part | Left KiCad project | Right KiCad project | Thickness |
| --- | --- | --- | --- |
| Logic | [left-logic](left-logic.kicad_pro) | [right-logic](right-logic.kicad_pro) | 1.6 mm |
| Switch plate | [left-plate](left-plate.kicad_pro) | [right-plate](right-plate.kicad_pro) | 1.2 mm |
| Base | [left-base](left-base.kicad_pro) | [right-base](right-base.kicad_pro) | 1.2 mm |

Each piece has its own closed manufacturing outline and drill set. The logic boards have independently routed matrices. The former TRRS jacks, their breakout tabs, and the electrical and mechanical bridges between halves have been removed. The modeled USB-C end of each controller sits flush with the outer edge of its logic PCB. The reset switches move 1 mm inward for PCB edge clearance.

## Switch and mounting hardware

- Use 48 Kailh Choc V1 (PG1350) switches. The pads retain Mercury's original Choc coordinates and 1.5 mm plated switch drills. Solder switches directly or fit optional Mill-Max sockets as described in the original build guide. The unused MX and Alps drills were removed from the new footprint because the legacy combination footprint put several drills through one another. [Original switch assembly](../legacy/mercury-42/docs/build_guide.md#switches)
- KiCad’s 3D Viewer uses the bundled Choc V1 STEP model to show the switch bodies. The model is from KiSwitch and is distributed under the MIT license. [Model source](https://github.com/kiswitch/kiswitch/blob/aefcf65038d48d2666ff14530d482be3c350fa6e/library/3dmodels/3d-library.3dshapes/SW_Kailh_Choc_V1.stp) · [Model license](models/KiSwitch-LICENSE.txt)
- Each half has eight aligned M2 standoff positions in the center-support layout. Two supports sit near the rear, two within the main key field, two near the lower row, and two at the thumb cluster. The plate and base have 2.3 mm non-plated M2 clearance holes. The logic board uses 3.8 mm non-plated pass-through holes for the original style of standoff body, up to 3.5 mm diameter. Use the original 7 mm Choc standoff height as the prototype starting point. [Original bill of materials](../legacy/mercury-42/docs/bill_of_materials.md)
- The battery bays are 9.69 mm wide between the straight walls. The widened wall overlaps 11 neighboring Ø4 mm Choc center-post openings by 0.20 mm. Those openings are circular reliefs in the routed bay profile. The left upper bay moves 2.30 mm toward the outer edge to maintain clearance to the separate center-post drill at its inner end. Use one protected 1S cell per half. A pack up to 9.0 mm wide and 42 mm long, including its wrap and leads, is a starting envelope for a dry fit. The two pad pairs on each half are alternative locations for the same supply.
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

KiCad 9.0.2 ERC passed both schematics. DRC passed all six boards, with no open nets or schematic-to-board mismatches on the logic boards. CAD checks counted 24 switch placements and 24 corresponding plate cutouts per half, aligned all eight mounting holes across each stack, and found no overlap between joined pieces. The front-facing plate and base seam is about 0.10 mm in CAD. Verify the fit on real milled parts, since router tolerances and the actual clone can affect assembly. There has been no physical assembly or wireless test.

[Prototype v1.6 fabrication files](../fabrication/prototype-v1.6/) contain one Gerber and drill archive per piece. Select the thickness from the table above when ordering. The separate BOM and bottom placement files cover the 24 diodes on each logic half. They use KiCad's unmirrored X coordinates and should be checked against the assembler's bottom-side preview. The [original 42-key fabrication files](../legacy/mercury-42/pcb/v1.2/) are in the archive.
