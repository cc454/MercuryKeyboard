#!/usr/bin/env python3
"""Build the two-up logic panel with KiCad 9's pcbnew (no autorouting).

Only rigid transforms, net namespaces, hidden mounting references, and the
rear-edge tabs change. Existing arcs, cutouts, pads, and tracks are copied.
Run from any directory; output defaults to hardware/panels/.
"""

import argparse
import hashlib
import json
from pathlib import Path
import uuid

import pcbnew

HARDWARE = Path(__file__).resolve().parent
NAME = "logic-top-to-top"
ORIGIN = (32.7375, 85.925)
GAP = 2.0
LOWER_EDGE = 77.0
UPPER_EDGE = LOWER_EDGE - GAP
TAB_X = tuple(x + ORIGIN[0] for x in (-21.0, -1.0, 58.0, 96.0))
TAB_ROOT = 7.0
HOLE_DIAMETER = 0.5
HOLE_PITCH = 0.75
HOLES_PER_ROW = 9
HOLE_INSET = 0.25
UUID_REPLACEMENTS = {}


def vector(x, y):
    return pcbnew.VECTOR2I(round(x * 1e6), round(y * 1e6))


def transform_xy(half, x, y):
    if half == "left":
        return x + ORIGIN[0], y + ORIGIN[1]
    return 209.55 - x + ORIGIN[0], -19.85 - y + ORIGIN[1]


def panel_ref(half, reference):
    # Only H1..H8 are duplicated between the individual boards. These fields
    # are hidden, so renumbering does not change the manufactured silkscreen.
    if half == "right" and reference.startswith("H"):
        return "H" + str(int(reference[1:]) + 8)
    return reference


def panel_net(half, name):
    return half.upper() + ":" + name if name else ""


def stable_id(item, key):
    # pcbnew exposes UUIDs as read-only. Replace their quoted serialization
    # after saving, including any references, to make regeneration repeatable.
    UUID_REPLACEMENTS[item.m_Uuid.AsString()] = str(uuid.uuid5(uuid.NAMESPACE_URL, "mercury/logic-panel/" + key))


def duplicate(item, key):
    try:
        copy = item.Duplicate()
    except TypeError:
        copy = pcbnew.Cast_to_BOARD_ITEM(item).Duplicate().Cast()
    stable_id(copy, key)
    if isinstance(copy, pcbnew.FOOTPRINT):
        original_children = [*item.Pads(), *item.GraphicalItems(), *item.GetFields()]
        for child, original in zip([*copy.Pads(), *copy.GraphicalItems(), *copy.GetFields()], original_children):
            stable_id(child, key + "/" + original.m_Uuid.AsString())
    return copy


def place(item, half):
    if half == "right":
        item.Rotate(vector(0, 0), pcbnew.EDA_ANGLE(180, pcbnew.DEGREES_T))
    item.Move(vector(*transform_xy(half, 0, 0)))


def edge(board, start, end, key, mid=None):
    shape = pcbnew.PCB_SHAPE(board)
    shape.SetLayer(pcbnew.Edge_Cuts)
    shape.SetWidth(pcbnew.FromMM(0.05))
    if mid is None:
        shape.SetShape(pcbnew.SHAPE_T_SEGMENT)
        shape.SetStart(vector(*start))
        shape.SetEnd(vector(*end))
    else:
        shape.SetShape(pcbnew.SHAPE_T_ARC)
        shape.SetArcGeometry(vector(*start), vector(*mid), vector(*end))
    stable_id(shape, key)
    board.Add(shape)


def add_tab_holes(board, index, x):
    footprint = pcbnew.FOOTPRINT(board)
    footprint.SetReference(f"MB{index}")
    footprint.SetValue("Breakaway_9x0.5_pitch0.75_two_rows")
    footprint.Reference().SetVisible(False)
    footprint.Value().SetVisible(False)
    footprint.SetAttributes(pcbnew.FP_EXCLUDE_FROM_POS_FILES | pcbnew.FP_EXCLUDE_FROM_BOM)
    footprint.SetPosition(vector(x, (LOWER_EDGE + UPPER_EDGE) / 2))
    stable_id(footprint, f"tab/{index}")
    board.Add(footprint)
    for row, y in enumerate((UPPER_EDGE - HOLE_INSET, LOWER_EDGE + HOLE_INSET)):
        for i in range(HOLES_PER_ROW):
            pad = pcbnew.PAD(footprint)
            pad.SetAttribute(pcbnew.PAD_ATTRIB_NPTH)
            pad.SetShape(pcbnew.PAD_SHAPE_CIRCLE)
            pad.SetDrillSize(vector(HOLE_DIAMETER, HOLE_DIAMETER))
            pad.SetSize(vector(HOLE_DIAMETER, HOLE_DIAMETER))
            pad.SetLayerSet(pcbnew.LSET.AllCuMask())
            pad.SetPosition(vector(x + (i - (HOLES_PER_ROW - 1) / 2) * HOLE_PITCH, y))
            stable_id(pad, f"tab/{index}/{row}/{i}")
            footprint.Add(pad)


def build(output):
    UUID_REPLACEMENTS.clear()
    # Initialize SWIG vector/track types before walking board geometry.
    vector(0, 0)
    pcbnew.PCB_TRACK(None)
    output.mkdir(parents=True, exist_ok=True)
    projects = [json.loads((HARDWARE / f"{half}-logic.kicad_pro").read_text()) for half in ("left", "right")]
    for section in ("board", "net_settings"):
        if projects[0][section] != projects[1][section]:
            raise ValueError(f"Source {section} settings differ; reconcile before panelizing")
    rules = (HARDWARE / "left-logic.kicad_dru").read_text()
    if rules != (HARDWARE / "right-logic.kicad_dru").read_text():
        raise ValueError("Source custom rules differ")

    template = pcbnew.LoadBoard(str(HARDWARE / "left-logic.kicad_pcb"))
    board = pcbnew.BOARD()
    board.GetDesignSettings().CloneFrom(template.GetDesignSettings())
    board.SetEnabledLayers(template.GetEnabledLayers())
    board.SetCopperLayerCount(template.GetCopperLayerCount())

    mapping, rear_edges, sources = [], {}, {}
    for half in ("left", "right"):
        path = HARDWARE / f"{half}-logic.kicad_pcb"
        source = pcbnew.LoadBoard(str(path))
        if source.Zones():
            raise ValueError("Source now has zones; add zone-preservation checks before generating")
        sources[half] = {"file": path.name, "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}
        nets = {"": board.GetNetInfo().GetNetItem("")}
        for name in source.GetNetsByName():
            name = str(name)
            if name:
                nets[name] = pcbnew.NETINFO_ITEM(board, panel_net(half, name))
                board.Add(nets[name])
        for footprint in source.GetFootprints():
            reference = footprint.GetReference()
            copy = duplicate(footprint, half + "/" + footprint.m_Uuid.AsString())
            copy.SetReference(panel_ref(half, reference))
            board.Add(copy)
            for pad, original in zip(copy.Pads(), footprint.Pads()):
                pad.SetNet(nets[original.GetNetname()])
            # Keep the original printed orientation through a 180 degree turn.
            for field in copy.GetFields():
                if field.IsKeepUpright():
                    angle = field.GetDrawRotation()
                    field.SetKeepUpright(False)
                    field.SetTextAngle(field.GetTextAngle() + angle - field.GetDrawRotation())
            place(copy, half)
            mapping.append({"half": half, "source": reference, "panel": copy.GetReference()})
        for track in source.GetTracks():
            copy = duplicate(track, half + "/" + track.m_Uuid.AsString())
            board.Add(copy)
            copy.SetNet(nets[track.GetNetname()])
            place(copy, half)
        for drawing in source.GetDrawings():
            copy = duplicate(drawing, half + "/" + drawing.m_Uuid.AsString())
            place(copy, half)
            # Replace just the long straight rear edge; all other original
            # outlines, including arcs and battery bay cutouts, remain exact.
            if (drawing.GetLayer() == pcbnew.Edge_Cuts and drawing.GetShape() == pcbnew.SHAPE_T_SEGMENT
                    and drawing.GetStart().y == pcbnew.FromMM(-8.925)
                    and drawing.GetEnd().y == pcbnew.FromMM(-8.925)):
                if half in rear_edges:
                    raise ValueError("Unexpected extra rear-edge segment")
                rear_edges[half] = sorted((copy.GetStart().x / 1e6, copy.GetEnd().x / 1e6))
            else:
                board.Add(copy)
    if set(rear_edges) != {"left", "right"}:
        raise ValueError("Missing rear edge")

    # Each interrupted rear edge meets semicircular slot ends of R1. The
    # attachment is 7 mm wide, narrowing to a 5 mm neck at the slot center.
    for half, y in (("left", LOWER_EDGE), ("right", UPPER_EDGE)):
        a, end = rear_edges[half]
        for i, x in enumerate(TAB_X):
            edge(board, (a, y), (x - TAB_ROOT / 2, y), f"rear/{half}/{i}")
            a = x + TAB_ROOT / 2
        edge(board, (a, y), (end, y), f"rear/{half}/end")
    for index, x in enumerate(TAB_X, 1):
        for sign in (-1, 1):
            end_x = x + sign * TAB_ROOT / 2
            edge(board, (end_x, UPPER_EDGE), (end_x, LOWER_EDGE), f"tab/{index}/arc/{sign}",
                 (end_x - sign * GAP / 2, (UPPER_EDGE + LOWER_EDGE) / 2))
        add_tab_holes(board, index, x)

    title = board.GetTitleBlock()
    title.SetTitle("Mercury 48 logic panel — top to top")
    title.SetRevision("v1.17 panel")
    title.SetComment(0, "2 mm routed gap; 4 mouse-bite tabs; separate before fitting rear controls/controllers")
    board.Save(str(output / f"{NAME}.kicad_pcb"))
    pcb_path = output / f"{NAME}.kicad_pcb"
    serialized = pcb_path.read_text().replace("${KIPRJMOD}/models/", "${KIPRJMOD}/../models/")
    for old, new in UUID_REPLACEMENTS.items():
        serialized = serialized.replace('"' + old + '"', '"' + new + '"')
    pcb_path.write_text(serialized)
    project = projects[0]
    project["meta"]["filename"] = NAME + ".kicad_pro"
    # Both boards currently use the same classes; update legacy named-net lists.
    for netclass in project["net_settings"]["classes"]:
        if "nets" in netclass:
            netclass["nets"] = [panel_net(half, net) for half in ("left", "right") for net in netclass["nets"]]
    (output / f"{NAME}.kicad_pro").write_text(json.dumps(project, indent=2) + "\n")
    (output / f"{NAME}.kicad_dru").write_text(rules + '''
# Only the opposing power-switch actuators overlap across the manufacturing
# gap. These parts are hand-fitted AFTER depanelization, never on the panel.
# All other courtyard pairs retain the source rules.
(rule "Power switches fitted after depanelization"
  (condition "(A.Reference == 'SW51' && B.Reference == 'SW52') || (A.Reference == 'SW52' && B.Reference == 'SW51')")
  (constraint courtyard_clearance (min 0mm))
  (severity ignore))
''')
    (output / "fp-lib-table").write_text((HARDWARE / "fp-lib-table").read_text().replace("${KIPRJMOD}/", "${KIPRJMOD}/../"))
    manifest = {
        "source_boards": sources, "gap_mm": GAP, "tab_centers_x_mm": TAB_X,
        "rear_edges_y_mm": [UPPER_EDGE, LOWER_EDGE], "tab_root_width_mm": TAB_ROOT,
        "tab_neck_width_mm": TAB_ROOT - GAP, "slot_end_radius_mm": GAP / 2,
        "mouse_bite_diameter_mm": HOLE_DIAMETER, "mouse_bite_pitch_mm": HOLE_PITCH,
        "holes_per_row": HOLES_PER_ROW, "row_inset_into_board_mm": HOLE_INSET,
        "transforms": {"left": {"rotation_deg": 0, "translation_mm": transform_xy("left", 0, 0)},
                       "right": {"rotation_deg": 180, "translation_mm": transform_xy("right", 0, 0)}},
        "references": sorted(mapping, key=lambda m: (m["half"], m["source"])),
    }
    (output / f"{NAME}.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(output / f"{NAME}.kicad_pcb")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=HARDWARE / "panels")
    build(parser.parse_args().output)
