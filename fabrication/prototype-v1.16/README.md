# Mercury 48 v1.16 — top-to-top logic panel

This release adds a **140.624 × 152 mm, two-layer, 1.6 mm logic-board panel**. The right half rotates 180° so the two rear edges face each other across a **2.00 mm routed gap**. Four perforated tabs join the halves. Plates and bases remain separate pieces.

![Logic panel](panel-preview.png)

## Files to order

Choose the panel **or** the two individual logic-board archives; both options make the same two circuits.

| Part | Fabrication archive | Thickness |
| --- | --- | --- |
| Left + right logic panel | [logic-top-to-top.zip](logic-top-to-top.zip) | 1.6 mm |
| Individual left logic | [left-logic.zip](left-logic.zip) | 1.6 mm |
| Individual right logic | [right-logic.zip](right-logic.zip) | 1.6 mm |
| Left plate / base, unchanged | [plate](../prototype-v1.14/left-plate.zip) / [base](../prototype-v1.14/left-base.zip) | 1.2 mm |
| Right plate / base, unchanged | [plate](../prototype-v1.9/right-plate.zip) / [base](../prototype-v1.13/right-base.zip) | 1.2 mm |

Each logic ZIP contains eight Gerbers and separate PTH/NPTH Excellon files. Order two-layer FR-4, 1 oz copper; request via tenting on both faces. Supply this as a **customer-panelized board with two different designs**, delivered joined, using routed slots and mouse bites rather than V-scoring. There are no external rails, tooling holes, or added fiducials. An assembler may need to add handling rails to its production panel; confirm that with the selected service.

Panelization does not guarantee a lower quote: [JLCPCB treats different designs joined by tabs or holes as multiple designs](https://jlcpcb.com/help/article/pcb-panelization). Compare the panel quote against the two individual archives. For PCBWay, have its engineer review the same files and clearances.

## Tab geometry and separation

![Rear-edge detail](panel-tabs.png)

The rear edges are at panel Y = 75.00 and 77.00 mm. Each tab has a 7.00 mm attachment width and a 5.00 mm neck between **R1.00 mm** slot ends. Each attachment has nine **Ø0.50 mm NPTH holes on 0.75 mm pitch**, with hole centers 0.25 mm inside the finished board edge. There are eight rows, 72 mouse-bite holes in total. These holes leave small scallops after separation.

| Tab | Panel X (mm) | Minimum tab/hole clearance to copper (mm) | Clearance to reset/power/controller envelopes, both halves (mm) |
| --- | ---: | ---: | ---: |
| MB1 | 11.7375 | 10.6870 | 23.525 |
| MB2 | 31.7375 | 2.0312 | 3.525 |
| MB3 | 90.7375 | 5.1714 | 7.250 |
| MB4 | 128.7375 | 5.6232 | 45.250 |

**Separate the boards before installing the power switches, reset switches, controller modules, or batteries.** The opposing power-switch actuators/courtyards overlap in the 2 mm gap, and USB plugs need access after separation. Diodes can be assembled on the joined panel. Support the boards close to the tabs, cut the perforated bridges with a suitable depaneling tool, and trim remaining projections flush with the original rear edges before building the stack.

The panel's custom rules exempt only the **SW51–SW52 courtyard pair** because those parts are fitted after separation. Other courtyard, electrical, drill, and copper-edge checks remain enabled. This panel is not intended to be powered or fully populated while joined.

## Source preservation and clearance correction

The panel is a derived manufacturing board: [KiCad project](../../hardware/panels/logic-top-to-top.kicad_pro), [board](../../hardware/panels/logic-top-to-top.kicad_pcb), and [source hashes/reference mapping](../../hardware/panels/logic-top-to-top.json). No panel schematic is provided; connectivity is checked against both individual logic boards and their schematics.

The circuit geometry uses rigid rotation/translation only, without mirroring. All 48 key positions, H mounting-hole axes, controller positions, battery cutouts, tracks, and 29 vias are retained. Left and right nets have separate `LEFT:` and `RIGHT:` prefixes. Component references are unchanged except the right half's hidden H1–H8 fields become H9–H16 in the panel. The individual right-board references and stack mapping remain H1–H8.

Panel validation exposed an inherited clearance at **U1 pad 15 beside SW9**, and **U2 pad 15 beside SW32**. The original KiCad 9.0.9 checks did not report it, but the panel check did; independent geometry measurements found approximately 0.149 mm NPTH-to-copper clearance. Both source boards and the shared controller footprint now use a 0.27 mm copper offset for pad 15, increasing that clearance to **0.2185 mm** while retaining a **0.18 mm minimum annular ring**. The Ø1.05 mm drills and all drill centers are unchanged. Other controller pads retain 0.25 mm minimum rings.

A rule confined to these pad/locating-hole pairs uses **0.20 mm hole-to-copper clearance**, matching [JLCPCB's published NPTH-to-track minimum](https://jlcpcb.com/capabilities/pcb-capabilities). Other hole clearances remain at 0.25 mm. This is a local manufacturing-minimum tradeoff, so the board files, measured clearance and ring requirements should accompany a PCBWay fabrication review. Neither the annular-ring rule nor the routing rules have been relaxed.

## Diode assembly

For the joined panel use [the 48-diode BOM](logic-top-to-top-diode-bom.csv) and [panel placement CSV](logic-top-to-top-diode-placement.csv). Only the diodes are included in this assembly package. Use the [left](left-logic-diode-placement.csv) and [right](right-logic-diode-placement.csv) placement CSVs only when ordering individual boards; their diode BOMs are unchanged ([left](../prototype-v1.4/left-logic-diode-bom.csv), [right](../prototype-v1.4/right-logic-diode-bom.csv)).

Coordinates follow KiCad's common, unmirrored view: CSV X is CAD X, CSV Y is negative CAD Y, with the same origin as the Gerbers/drills. Panel diode rotations are **180° on the left and 0° on the rotated right**, all on the bottom layer. Check the assembler's bottom preview against the PCB cathode bars before approving placement. The PNG previews combine both copper layers and are not mirrored bottom assembly drawings.

## Validation and regeneration

- [DRC summary](drc-summary.json): KiCad 9.0.9, zero reported violations and zero unrouted connections on the panel and both individual logic boards; individual schematic parity passes. The specific assembly-only courtyard exception is described above.
- [Panel verification](panel-verification.json): 122 source footprints, 720 trace segments, 29 vias, all pad geometry and net mappings preserved; 88 isolated nets, 396 exported drills, 48 placement entries, and both mask Gerbers checked. Minimum via-to-mask-opening clearances are 0.4426 mm front / 0.3458 mm back.
- [Routing verification](routing-verification.json): both individual boards retain the v1.15 diode arrangement, direct switch connections, via tenting, and solderability clearances.
- [Stack verification](stack-verification.md): all mounting axes, 48 key/plate openings, and controller/base clearances still align. Plates and bases are unchanged.

Run from the repository root with KiCad 9.0.9, its Python `pcbnew`, `shapely`, and `matplotlib` installed:

```sh
/usr/bin/python3 hardware/panelize_logic.py
/usr/bin/python3 hardware/export_logic_panel.py
/usr/bin/python3 hardware/verify_panel.py --fabrication-dir fabrication/prototype-v1.16
/usr/bin/python3 hardware/verify_stack.py > fabrication/prototype-v1.16/stack-verification.md
```

The exporter runs DRC, checks schematic parity on individual boards, and rejects stale panels before producing the archives. The verifier also independently checks round NPTH-to-copper clearance to catch clearance problems missed by DRC. Physical depanelization, assembly fit, and wireless testing remain to be performed on the prototype.
