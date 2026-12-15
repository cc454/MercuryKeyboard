# Mercury 48 v1.17 — matching power-switch spacing

The right power switch **SW52 moves 1.45 mm left**, from X = 191.00 to **189.55 mm**, matching the left half's existing **10.475 mm power-to-reset spacing along the rear edge**. Both reset switches and controller/USB-C positions stay fixed. The switch orientation and distance from the rear edge also stay fixed.

| Half | Reset X (mm) | Power X (mm) | Horizontal spacing (mm) |
| --- | ---: | ---: | ---: |
| Left | 9.525 | 20.000 | 10.475 |
| Right | 200.025 | 189.550 | 10.475 |

On the top-to-top panel, both power-switch centers now have X = **52.7375 mm**; the reset centers remain at X = 42.2625 mm. Only four local power-trace segments and the right POWER labels on both faces move with SW52. No vias are added or moved. Other components, mounting holes, key positions, battery bays, outlines, and plate/base geometry are unchanged.

![Aligned rear controls](panel-tabs.png)

## Fabrication and assembly files

Choose the joined panel or the two individual logic boards. The panel remains **140.624 × 152 mm**, with a **2 mm routed gap**, R1 slot ends, and four perforated tabs clear of the rear controls. Order two-layer FR-4, 1 oz copper, **1.6 mm thick**, with via tenting on both faces.

| Logic board option | Gerbers and drills | Diode placement |
| --- | --- | --- |
| Top-to-top pair | [Panel ZIP](logic-top-to-top.zip) | [48-diode placement](logic-top-to-top-diode-placement.csv) and [combined BOM](logic-top-to-top-diode-bom.csv) |
| Individual left | [Left ZIP](left-logic.zip) | [Left placement](left-logic-diode-placement.csv), [unchanged BOM](../prototype-v1.4/left-logic-diode-bom.csv) |
| Individual right | [Right ZIP](right-logic.zip) | [Right placement](right-logic-diode-placement.csv), [unchanged BOM](../prototype-v1.4/right-logic-diode-bom.csv) |

The unchanged 1.2 mm stack pieces are [left plate](../prototype-v1.14/left-plate.zip), [left base](../prototype-v1.14/left-base.zip), [right plate](../prototype-v1.9/right-plate.zip), and [right base](../prototype-v1.13/right-base.zip). [Full panel preview](panel-preview.png) · [KiCad project](../../hardware/panels/logic-top-to-top.kicad_pro)

**Separate the panel before installing the rear power/reset switches, controllers, or batteries.** The existing SW51/SW52 courtyard exception remains necessary while the boards are joined. Diodes can be assembled on the joined panel; their placement coordinates and rotations are unchanged from the v1.16 panel. Match the placement CSV to the archive being ordered and verify polarity in the assembler's preview.

The [v1.16 panel notes](../prototype-v1.16/#tab-geometry-and-separation) still describe the tab dimensions, trimming, lack of handling rails/fiducials, and quoting as two different designs. Minimum tab/hole clearance remains **2.0312 mm to copper** and **3.525 mm to the control envelopes**.

## Verification

KiCad 9.0.9 reports zero DRC violations and zero unrouted connections on both individual logic boards and the panel, with the existing assembly-only power-switch courtyard exception. Schematic parity passes for both individual boards. Independent checks verify the identical switch spacing, fixed reset/controller anchors, 396 exported drills, 48 diode placements, mask openings, and all copied panel pad/track/net geometry. The unchanged stack still passes all H-hole and key/plate alignment checks.

This release also repairs the existing controller-pad-15 clearance rule's selector: it now uses `memberOfFootprint()` and the NPTH pad type to identify the intended U1/SW9 and U2/SW32 pairs. The **0.20 mm local limit**, **0.2185 mm measured clearance**, and all pad copper/drill geometry are unchanged from v1.16. Other hole clearances retain their 0.25 mm requirement. A diagnostic run raising only that local rule to 0.30 mm reported both expected pair violations, confirming the selector works.

- [DRC summary](drc-summary.json)
- [Panel geometry, control spacing, drills and assembly verification](panel-verification.json)
- [Routing and via solderability verification](routing-verification.json)
- [Stack alignment verification](stack-verification.md)

Regenerate with KiCad 9.0.9 and Python `pcbnew`, `shapely`, and `matplotlib`:

```sh
/usr/bin/python3 hardware/panelize_logic.py
/usr/bin/python3 hardware/export_logic_panel.py
/usr/bin/python3 hardware/verify_panel.py --fabrication-dir fabrication/prototype-v1.17
/usr/bin/python3 hardware/verify_stack.py > fabrication/prototype-v1.17/stack-verification.md
```

Physical depanelization, assembled fit, and functional/wireless tests remain to be performed on the prototype.
