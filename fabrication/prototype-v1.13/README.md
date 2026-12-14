# Mercury 48 prototype v1.13 fabrication

This revision repairs the controller and battery-adjacent switch copper rings, makes the reset switch locating holes unplated, and adds open rear controller notches to both base boards. Use these logic and base files together with the unchanged v1.9 switch plates.

| Part | Left | Right | Thickness |
| --- | --- | --- | --- |
| Logic PCB | [left-logic.zip](left-logic.zip) | [right-logic.zip](right-logic.zip) | 1.6 mm |
| Switch plate | [left-plate.zip](../prototype-v1.9/left-plate.zip) | [right-plate.zip](../prototype-v1.9/right-plate.zip) | 1.2 mm |
| Base | [left-base.zip](left-base.zip) | [right-base.zip](right-base.zip) | 1.2 mm |

Order the logic boards as two-layer, 1 oz copper. Their component-hole annular rings are at least 0.18 mm; the controller rings are 0.25 mm. The six switch pads beside the battery bays use the 0.18 mm minimum to preserve their Ø1.50 mm holes and 0.255 mm copper-to-cutout clearance. This meets [JLCPCB's published two-layer, 1 oz PTH minimum](https://jlcpcb.com/capabilities/pcb-capabilities); check the chosen manufacturer's process before ordering. The two Ø0.75 mm locating holes for each YD-3414 reset switch are now in the NPTH drill file. Its four SMD solder pads are retained.

Both base notches follow the existing 34.5 × 18.2 mm controller envelope, with 1 mm clearance on the sides and inward end and R1 inward corners. Their overall openings are 20.2 mm wide and 35.5 mm deep from the existing rear edge. They open directly at that edge, without extending the board or moving the controllers. The USB-C alignment on the logic boards is unchanged. Left base H3 has a 0.90 mm web between its hole and the notch; check this during assembly.

![Base notches around the existing controller envelopes](base-cutouts.png)

The selected battery pack has been measured to fit the existing bays, and the selected controller's charging current is confirmed at 100 mA. Battery-bay outlines, all drill positions and diameters, the matrix pin map, and all eight mounting positions per half remain unchanged. Reset-hole plating is the only change to the drill classification.

For diode assembly, the previous BOM and placement files still apply:

- Left logic PCB: [diode BOM](../prototype-v1.4/left-logic-diode-bom.csv) · [bottom placement](../prototype-v1.9/left-logic-diode-placement.csv)
- Right logic PCB: [diode BOM](../prototype-v1.4/right-logic-diode-bom.csv) · [bottom placement](../prototype-v1.9/right-logic-diode-placement.csv)

Check diode polarity against the assembler's bottom-side preview. Hand-solder the reset, power, and key switches and the controller headers according to the [hardware instructions](../../hardware/README.md#switch-and-mounting-hardware).

## Validation

KiCad 9.0.9 reports zero ERC violations on both schematics and zero DRC violations on all six boards, including the new component annular-ring rules. Both logic boards have zero unrouted connections and zero schematic-parity issues. Geometry checks confirm that the only board-outline changes are the two base notches, that the nominal controller clearance is 1 mm, and that all mounting positions and drill sizes are preserved. All 48 matrix positions and diode placement entries match the boards.

A complete physical assembly and wireless test are still pending.

## Regenerating the four changed board archives

From the repository root, export each changed board with KiCad 9.0.9 using explicit manufacturing settings. For example:

```sh
kicad-cli pcb drc --severity-all --all-track-errors --schematic-parity --exit-code-violations hardware/left-logic.kicad_pcb
kicad-cli pcb export gerbers --no-protel-ext --subtract-soldermask \
  --layers F.Cu,B.Cu,F.Mask,B.Mask,F.Silkscreen,B.Silkscreen,Edge.Cuts,B.Paste \
  --output /tmp/mercury-left-logic/ hardware/left-logic.kicad_pcb
kicad-cli pcb export drill --excellon-separate-th \
  --output /tmp/mercury-left-logic/ hardware/left-logic.kicad_pcb
```

Repeat for right logic and both bases; omit `B.Paste` and schematic parity for the base boards. Archive the `.gbr` and `.drl` files at the ZIP root. Do not use `--board-plot-params`: the older saved plot settings include drill marks and differ from the manufacturing settings used here. The existing v1.9 switch-plate archives are unchanged.
