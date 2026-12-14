# Mercury 48 prototype v1.14 fabrication

Left H3 moves from (26.00, 9.525) to (20.00, 28.575) mm on the logic board, switch plate, and base. The move is 19.05 mm down and 6 mm left in KiCad coordinates. It clears the controller notch without changing copper routing, key positions, controller positions, or any routed outline.

**Use all three v1.14 left-board archives together.** Earlier left boards have H3 in the old position. The right stack is unchanged; its matching files are linked below.

| Part | Left | Right (unchanged) | Thickness |
| --- | --- | --- | --- |
| Logic PCB | [left-logic.zip](left-logic.zip) | [right-logic.zip](../prototype-v1.13/right-logic.zip) | 1.6 mm |
| Switch plate | [left-plate.zip](left-plate.zip) | [right-plate.zip](../prototype-v1.9/right-plate.zip) | 1.2 mm |
| Base | [left-base.zip](left-base.zip) | [right-base.zip](../prototype-v1.13/right-base.zip) | 1.2 mm |

The v1.13 annular-ring repairs, reset locating NPTH holes, and controller notches are retained. Order the logic boards as two-layer, 1 oz copper, with a minimum 0.18 mm component-hole annular ring. The selected battery fit and 100 mA charging confirmations still apply.

## Clearance and alignment

Distances below are from the drill edge to the routed edge, not center-to-edge distances.

| Check | Result |
| --- | --- |
| Left base H3 to controller notch | 7.3822 mm (previously 0.90 mm) |
| Left plate H3 to nearest key opening | 1.3750 mm |
| Smallest web around any left base mounting hole | 3.3196 mm at H8 |
| Smallest web around any right base mounting hole | 2.9875 mm at H5, beside the controller notch |
| Mounting axes | All H1–H8 coincide exactly across logic, plate, and base on both halves |
| Keys | All 48 logic-board switch centers match their unique plate openings and matrix coordinates within 0.001 mm |
| Controller envelope to base | 1.00 mm nominal on the sides and inward end; rear remains open and USB position unchanged |

![Logic, plate, and base overlay with all mounting holes and key centers](stack-alignment.png)

The [full verification report](stack-verification.md) lists every mounting coordinate, its clearances on all three boards, and every key/opening alignment. The base has no key openings. Existing plate/logic perimeter differences at a few joins are at most about 0.0113 mm at polygon vertices; the full plate perimeter fits within 0.02 mm of the logic-board material. These profiles are unchanged.

KiCad 9.0.9 DRC passes all six boards with zero violations and zero unconnected items. Both logic boards have zero schematic-parity issues. The only CAD geometry edits since v1.13 are the three left H3 footprint positions; all other holes, footprints, tracks, and board outlines are preserved. A physical stack assembly is still needed to check screw heads, standoff height, solder protrusion, and manufacturing tolerances.

All eight mounting holes in each of the six linked drill archives match the source positions within 0.001 mm of export rounding. The reused right plate's Edge.Cuts Gerber matches a fresh source export, excluding metadata. The three new left archives contain the freshly exported Gerbers and drills.

For diode assembly, the previous files remain valid:

- Left logic PCB: [diode BOM](../prototype-v1.4/left-logic-diode-bom.csv) · [bottom placement](../prototype-v1.9/left-logic-diode-placement.csv)
- Right logic PCB: [diode BOM](../prototype-v1.4/right-logic-diode-bom.csv) · [bottom placement](../prototype-v1.9/right-logic-diode-placement.csv)

Follow the [hardware assembly notes](../../hardware/README.md#switch-and-mounting-hardware) for the controllers, batteries, switches, and standoffs.

## Reproducing the checks and archives

From the repository root, using KiCad 9.0.9 and a Python environment with `pcbnew` and `shapely`:

```sh
/usr/bin/python3 hardware/verify_stack.py > fabrication/prototype-v1.14/stack-verification.md
kicad-cli pcb drc --severity-all --all-track-errors --schematic-parity --exit-code-violations hardware/left-logic.kicad_pcb
kicad-cli pcb export gerbers --no-protel-ext --subtract-soldermask \
  --layers F.Cu,B.Cu,F.Mask,B.Mask,F.Silkscreen,B.Silkscreen,Edge.Cuts,B.Paste \
  --output /tmp/mercury-left-logic/ hardware/left-logic.kicad_pcb
kicad-cli pcb export drill --excellon-separate-th \
  --output /tmp/mercury-left-logic/ hardware/left-logic.kicad_pcb
```

Run DRC for the other five boards, omitting schematic parity for plates/bases. Repeat the exports for left plate and left base, omitting `B.Paste`. Archive only `.gbr` and `.drl` files at each ZIP's root. Do not use `--board-plot-params`, since older saved settings include drill marks. The right-side archives are reused unchanged.
