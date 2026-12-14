# Mercury 48 prototype v1.15 fabrication

Both logic boards are rerouted around a consistent diode layout. Every diode sits 1.00 mm in +X and 3.80 mm in +Y from its switch center, on the bottom layer at 180° CAD rotation. Each switch-to-diode connection is a single straight 4.45 mm back-layer trace with no via. References and cathode markings on both PCB faces follow the new positions and orientation.

**Use the v1.15 diode placement CSVs with these logic boards.** The previous placement files have different coordinates and rotations. The diode parts and BOM quantities are unchanged.

| Part | Left | Right | Thickness |
| --- | --- | --- | --- |
| Logic PCB | [left-logic.zip](left-logic.zip) | [right-logic.zip](right-logic.zip) | 1.6 mm |
| Switch plate (unchanged) | [left-plate.zip](../prototype-v1.14/left-plate.zip) | [right-plate.zip](../prototype-v1.9/right-plate.zip) | 1.2 mm |
| Base (unchanged) | [left-base.zip](../prototype-v1.14/left-base.zip) | [right-base.zip](../prototype-v1.13/right-base.zip) | 1.2 mm |

These versions preserve the aligned H3 mounting position from v1.14. The controller and key positions, battery bays, board outlines, and component drill positions are unchanged. The v1.13 copper-ring repairs, reset locating NPTH holes, and controller notches are retained. Order the logic boards as two-layer, 1 oz copper with a minimum 0.18 mm component-hole annular ring. Both sides request via tenting; check the manufacturer's mask preview.

## Routing and solderability

| Measurement | Left: previous → v1.15 | Right: previous → v1.15 |
| --- | --- | --- |
| Vias | 46 → **13** | 50 → **16** |
| Trace segments | 407 → 342 | 431 → 378 |
| Total trace length | 1933.366 → 1698.862 mm | 1933.639 → 1714.762 mm |
| Straight, via-free switch-to-diode connections | 24 in v1.15 | 24 in v1.15 |
| Minimum via copper edge to any exported pad-mask opening | **0.4426 mm** | **0.3458 mm** |

All traces are 0.25 mm wide. Vias use Ø0.65 mm copper and Ø0.30 mm drills, giving 0.175 mm annular rings. The routing removes all diode via-in-pad placements and all vias from beneath diode bodies. Remaining vias stay at least 0.25 mm from component pad openings on both faces, including pads on the same net. The CAD physical-clearance rule and the separate mask-Gerber check enforce this distinction.

Rows and columns follow simple horizontal, vertical, and diagonal paths where the battery bays, controller headers, and mounting holes permit. Power and reset nets retain their original connections. The routing was rebuilt with direct local switch connections, pad/body via keepouts, clearance margins around routed cutouts, and local route optimization, then checked in KiCad and visually reviewed. This reduces total trace length by about 12% and via count by about 70%.

- [Left routing preview](left-routing.png)
- [Right routing preview](right-routing.png)
- [Routing and per-via clearance report](routing-verification.json)
- [All mounting holes and key-opening alignments](stack-verification.md)

The previews show both copper layers in the common KiCad coordinate view, not a mirrored bottom-side assembly view. The diode band must match the pad-1 cathode marking on the actual board.

## Diode assembly files

| Board | BOM (unchanged parts) | New bottom placement |
| --- | --- | --- |
| Left logic | [diode BOM](../prototype-v1.4/left-logic-diode-bom.csv) | [left-logic-diode-placement.csv](left-logic-diode-placement.csv) |
| Right logic | [diode BOM](../prototype-v1.4/right-logic-diode-bom.csv) | [right-logic-diode-placement.csv](right-logic-diode-placement.csv) |

Placement CSVs use KiCad's unmirrored X coordinate and negated Y coordinate, as in earlier releases; rotation is now 180° for every diode. Check polarity and orientation against the assembler's bottom-side preview before ordering. Follow the [hardware assembly notes](../../hardware/README.md#switch-and-mounting-hardware) for the controllers, batteries, switches, and standoffs.

## Validation and regeneration

KiCad 9.0.9 reports zero DRC violations on all six boards, zero unrouted connections, zero logic schematic-parity issues, and zero ERC violations on both schematics. The new via-to-pad physical-clearance rule is included in those checks. All 48 switch/diode matrix connections and the new diode placement entries match. All H1–H8 axes align across both three-board stacks, and all 48 key centers match their plate openings.

From the repository root, using KiCad 9.0.9 and Python with `pcbnew` and `shapely`:

```sh
/usr/bin/python3 hardware/verify_routing.py --fabrication-dir fabrication/prototype-v1.15
/usr/bin/python3 hardware/verify_stack.py
kicad-cli pcb drc --severity-all --all-track-errors --schematic-parity --exit-code-violations hardware/left-logic.kicad_pcb
kicad-cli sch erc --severity-all --exit-code-violations hardware/left-logic.kicad_sch
kicad-cli pcb export gerbers --no-protel-ext --subtract-soldermask \
  --layers F.Cu,B.Cu,F.Mask,B.Mask,F.Silkscreen,B.Silkscreen,Edge.Cuts,B.Paste \
  --output /tmp/mercury-left-logic/ hardware/left-logic.kicad_pcb
kicad-cli pcb export drill --excellon-separate-th \
  --output /tmp/mercury-left-logic/ hardware/left-logic.kicad_pcb
```

Repeat for right logic. Run DRC on the plates and bases without `--schematic-parity`. Archive the `.gbr` and `.drl` files at the ZIP root; do not use `--board-plot-params`, since older plot settings include drill marks. The mask check reads the exported Gerbers and checks the entire via copper ring against every mask opening, rather than relying on a via's tenting flag.

The selected battery fit and 100 mA charging confirmations still apply. A physical stack assembly and functional/wireless test remain necessary; these checks establish CAD connectivity, clearances, and alignment.
