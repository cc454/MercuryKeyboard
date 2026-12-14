# Mercury 48 wireless prototype

The approved layout is available as a [Keyboard Layout Editor JSON file](layout.kle.json) and an [SVG preview](layout.svg). Each half has three rows of seven keys and three thumb keys at a 19.05 mm pitch. The home row steps ¼u right from the top row, and the bottom row steps ½u left from home. Prototype v1.7 insets the outer profile of each plate and base by 1.60 mm and each logic board by 0.80 mm relative to v1.6. At the approved key spacing, the gap between the plate edges is about 3.30 mm. Switch centers across the gap are one pitch apart in every row.

Open the `.kicad_pro` file for the part you want to edit. Each project loads its local footprint libraries.

| Part | Left KiCad project | Right KiCad project | Thickness |
| --- | --- | --- | --- |
| Logic | [left-logic](left-logic.kicad_pro) | [right-logic](right-logic.kicad_pro) | 1.6 mm |
| Switch plate | [left-plate](left-plate.kicad_pro) | [right-plate](right-plate.kicad_pro) | 1.2 mm |
| Base | [left-base](left-base.kicad_pro) | [right-base](right-base.kicad_pro) | 1.2 mm |

Each piece has its own closed manufacturing outline and drill set. The logic boards have independently routed matrices. In v1.8, both controllers face the rear. The USB-C face defined by the controller footprint is flush with the existing rear edge of each logic PCB. Check plug clearance with the actual clone when sizing the case openings. Both reset switches move 0.80 mm farther inward relative to v1.6 to clear the trimmed outline. In v1.10 each logic board gains a battery switch beside reset, with the switch housing flush with the rear edge.

Prototype v1.13 adds an open rear notch to each base around the existing 34.5 × 18.2 mm controller envelope. The measured module is 33 × 18 mm; the larger CAD envelope is retained for additional room. Each notch is 20.2 mm wide and 35.5 mm deep from the existing rear edge, with 1.00 mm clearance on the sides and inward end and R1 inward corners. No extra clearance is added beyond the rear edge. The controller positions, USB alignment, logic-board outlines, and battery bays are unchanged. In v1.14, left H3 moves to (20.00, 28.575) mm on all three boards, increasing the material between its Ø2.3 mm base hole and the notch from 0.90 mm to 7.3822 mm. The right base's nearest mounting hole is H5, with 2.9875 mm to the notch. [Current fabrication files](../fabrication/prototype-v1.15/) · [Stack overlay](../fabrication/prototype-v1.14/stack-alignment.png)

## Switch and mounting hardware

- Solder the 48 Kailh Choc V1 (PG1350) switches directly to the logic PCBs. The switch terminals use 1.50 mm plated holes. Dry-fit the controllers over the finished solder joints before installing the headers. [Bill of materials](BOM.md)
- Before fitting SW8 (left) and SW31 (right), clip the plastic side locating peg on the right when viewed from the key side (+X in KiCad). Cut it flush with the housing so the switch seats flat. Keep the center post, the other locating peg, and both electrical pins. The PCB omits the drill for the clipped peg.
- KiCad’s 3D Viewer uses the bundled Choc V1 STEP models, including a variant that shows the clipped peg on SW8 and SW31. The original model is from KiSwitch and is distributed under the MIT license. [Model source](https://github.com/kiswitch/kiswitch/blob/aefcf65038d48d2666ff14530d482be3c350fa6e/library/3dmodels/3d-library.3dshapes/SW_Kailh_Choc_V1.stp) · [Model license](models/KiSwitch-LICENSE.txt)
- Each half has eight aligned M2 standoff positions in the center-support layout. In v1.14, left H3 moves from (26.00, 9.525) to (20.00, 28.575) mm on all three boards: one key pitch down and 6 mm left. This clears the base notch, existing logic-board copper, and neighboring plate openings without rerouting. The left H3 plate hole retains 1.375 mm of material to the nearest key opening. All other mounting positions are unchanged. In v1.9 the support between the battery bays moves to Y = 21.9425 mm across all three boards. Left H5 and right H4 now each have 2.2925 mm from the edge of the logic-board hole to either facing bay wall. The plate and base have 2.3 mm non-plated M2 clearance holes. The logic board uses 3.8 mm non-plated pass-through holes for the original style of standoff body, up to 3.5 mm diameter. Use the original 7 mm Choc standoff height as the prototype starting point. [Original bill of materials](../legacy/mercury-42/docs/bill_of_materials.md)
- The battery bays are 10.19 mm wide between the straight walls. The lower openings are 47.00 mm long on the left and 47.175 mm on the right. Their straight battery openings are 10.70 mm from the outer logic PCB edge at the closest point. The integrated Ø4 mm switch-post reliefs extend to within about 7.10 mm of that edge. Each lower bay merges with two switch-post holes through rounded transitions. The upper bays retain their five integrated switch-post reliefs. In v1.13 the six adjacent Choc terminal pads have a 1.86 mm minor dimension and a Ø1.50 mm plated bore, giving a 0.18 mm annular ring and 0.255 mm copper-to-cutout clearance.
- Fit the YD-3414 reset switch on the base-facing side beside the power switch. Its two Ø0.75 mm locating holes are unplated; solder its four surface-mount pads. Pressing reset connects the controller's RST pin to GND.
- Both PCB faces identify the reset and power switches and show an arrow toward the nice!nano USB-C port. The bar beside each diode reference or symbol marks pad 1, the cathode. Match the band on the diode body to that bar when placing the diodes on the base-facing side.
- Install SW51 (left) and SW52 (right) from the base-facing side before fitting the Choc switches. Use the through-hole YSS-1203 with the 2 mm actuator. The front of the switch housing sits flush with the rear logic-board edge. The three Ø0.80 mm plated holes expose solder pads on both faces. The Choc housings occupy the key side above these locations. Trim the power-switch leads and keep the key-side solder joints as close to flush as possible, within 0.15 mm of the board surface. Dry-fit the adjacent Choc switch and the base before final assembly. Check that both actuator positions clear the case opening. [Switch drawing](https://asset.conrad.com/media10/add/160267/c1/-/en/001565760DS00/datenblatt-1565760-tru-components-1386941-yss-1203-schiebeschalter-6-vdc-03-a-2-x-ausein-1-st.pdf)
- Use one protected 1S LiPo per half. Connect its positive lead to VBAT and its negative lead to GND on either local pad pair. Both pairs on a half share VBAT and GND. The battery switch connects the local VBAT pads to the controller’s B+ pin in the ON position. USB can still power the controller in OFF, but charging requires ON. The halves have independent battery circuits and charge through their respective USB-C ports. Measure the wrapped pack, protection board, and wire exit before ordering. A pack measuring 10.00 mm across has 0.19 mm total nominal side clearance before milling and pack tolerances.
- Mount the nice!nano under the logic PCB with its component side facing the logic PCB and its USB-C port toward the rear arrow. Viewed from the key side with the USB-C edge at the top, the module’s dedicated B- corner is on the left and B+ is on the right. The logic PCB connects through the standard header rows. Its B- silkscreen points to GND, the third standard hole down on the left, and its B+ silkscreen points to RAW, the first standard hole on the right, which is switched battery positive. The module’s separate corner battery pads are outside the logic PCB’s header pattern. Before attaching a battery, verify continuity on the actual clone from RAW to B+ and from GND to B-. Dry-fit the controller over the switch joints to check the header height. [nice!nano v2 pinout](https://nicekeyboards.com/docs/nice-nano/pinout-schematic) · [Original controller mounting](../legacy/mercury-42/docs/build_guide.md#controller-board-header-pins)

The prototype builder measured the selected 501040 3.7 V 180 mAh pack and confirmed that it fits the existing bay, and confirmed 100 mA charging on the selected controller. These confirmations apply to those parts; verify other packs and clones separately.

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

## Routing and diode placement

Prototype v1.15 places every diode 1.00 mm in +X and 3.80 mm in +Y from its switch center, on the bottom layer at 180° CAD rotation. All 48 use the same standard SOD-123 footprint and orientation. Each switch pad 1 connects directly to diode pad 2 with a straight 4.45 mm back-layer trace and no via. Both faces have updated diode references and cathode markings. Align the diode band with the pad-1 bar; use the new v1.15 placement files for assembly.

Both logic boards are rerouted with 0.25 mm traces and Ø0.65/0.30 mm vias. The left half drops from 46 to 13 vias and the right from 50 to 16. Combined trace length drops from 3867.0 to 3413.6 mm. Routes follow the key rows and columns where the controller headers and battery cutouts permit. Remaining vias sit outside diode bodies and at least 0.25 mm from component pad openings, including pads on the same net. Actual minimum gaps in the exported solder-mask files are 0.4426 mm on the left and 0.3458 mm on the right, measured from the via copper edge. Both faces request via tenting.

The [routing check](verify_routing.py) verifies diode placement and polarity nets, the 48 direct switch connections, all via locations, and the actual exported mask openings and assembly CSVs. Run `/usr/bin/python3 hardware/verify_routing.py --fabrication-dir fabrication/prototype-v1.15` from the repository root with KiCad 9's `pcbnew` and Python `shapely`. The checked-in [routing report](../fabrication/prototype-v1.15/routing-verification.json) lists every via and its nearest pad-opening clearance. KiCad also enforces a 0.25 mm physical via-to-pad clearance rule, including same-net pads.

## Verification and fabrication

KiCad 9.0.9 ERC passed both schematics. DRC passed all six boards, with no open nets or schematic-to-board mismatches on the logic boards. Both logic projects enforce a 0.18 mm minimum component-hole annular ring, with 0.25 mm preferred, and a separate 0.15 mm minimum via ring. The controller pads have 0.25 mm minimum rings after reducing their copper offsets to 0.20 mm; the header drill positions and Ø1.05 mm bores are unchanged. The rerouted matrices retain their 0.20 mm electrical net clearance.

The 0.18 mm component rule targets standard two-layer, 1 oz fabrication: [JLCPCB's published minimum](https://jlcpcb.com/capabilities/pcb-capabilities). The six pads beside the battery bays use this minimum to preserve both the existing switch holes and the measured battery fit. Recheck these rules if ordering a different copper weight or process.

The repeatable [stack check](verify_stack.py) confirms all eight mounting axes exactly match across each stack, and each of the 48 logic-board key centers matches its unique plate opening and matrix coordinate within 0.001 mm. Plate opening shapes and sizes also match within 0.001 mm. The base cutouts retain 1.00 mm nominal clearance around the controller envelope. See the [full coordinate and clearance report](../fabrication/prototype-v1.15/stack-verification.md), which also records small existing outer-profile differences. Run `/usr/bin/python3 hardware/verify_stack.py` from the repository root with KiCad 9's `pcbnew` and Python `shapely` installed; run DRC separately for copper and drill clearances. Verify the fit on real milled parts, since router tolerances and the actual clone can affect assembly. There has been no complete physical assembly or wireless test.

[Prototype v1.15 fabrication files](../fabrication/prototype-v1.15/) link to one Gerber and drill archive per piece. Use the two v1.15 logic boards with the plate/base versions linked there: left plate/base v1.14, right plate v1.9, and right base v1.13. These preserve the aligned H3 mounting position. The v1.15 diode placement CSVs replace the v1.9 placement files; do not use the old positions or rotations for these logic boards. Select the thickness from the table above when ordering. The separate BOM and bottom placement files cover the 24 diodes on each logic half. They use KiCad's unmirrored X coordinates and should be checked against the assembler's bottom-side preview. The [original 42-key fabrication files](../legacy/mercury-42/pcb/v1.2/) are in the archive.
