#!/usr/bin/env python3
"""Verify the panel against both source boards and optional fabrication files.

Requires KiCad 9 pcbnew and shapely. Checks complete pad/track geometry and
net mapping independently of DRC, including normally unconnected NPTH pads.
Run KiCad DRC separately; this is a manufacturing panel without a schematic.
"""

import argparse
from collections import Counter
import csv
import hashlib
import json
import math
from pathlib import Path
import re
from zipfile import ZipFile

import pcbnew
from shapely.affinity import affine_transform
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

from panelize_logic import (GAP, HARDWARE, HOLE_DIAMETER, HOLE_INSET, HOLE_PITCH,
                            HOLES_PER_ROW, LOWER_EDGE, NAME, TAB_ROOT, TAB_X,
                            UPPER_EDGE, panel_net, panel_ref, transform_xy, vector)
from verify_routing import mask_openings, pad_polygon, require, xy


def transformed(geometry, half):
    tx, ty = transform_xy(half, 0, 0)
    sign = 1 if half == "left" else -1
    return affine_transform(geometry, [sign, 0, 0, sign, tx, ty])


def substrate(board):
    polygons = pcbnew.SHAPE_POLY_SET()
    require(board.GetBoardPolygonOutlines(polygons), "Invalid board outline")
    require(polygons.OutlineCount() == 1, "Panel/board must be one connected piece")
    def chain(c):
        return [xy(c.CPoint(i)) for i in range(c.PointCount())]
    result = Polygon(chain(polygons.Outline(0)),
                     [chain(polygons.Hole(0, i)) for i in range(polygons.HoleCount(0))])
    require(result.is_valid, "Self-intersecting outline")
    return result


def round_point(point):
    return tuple(round(v, 6) for v in point)


def track_signature(track, half=None):
    def point(v):
        p = xy(v)
        return round_point(transform_xy(half, *p) if half else p)
    name = panel_net(half, track.GetNetname()) if half else track.GetNetname()
    if isinstance(track, pcbnew.PCB_VIA):
        return ("via", name, point(track.GetPosition()), track.GetWidth(pcbnew.F_Cu),
                track.GetDrillValue(), track.IsTented(pcbnew.F_Cu), track.IsTented(pcbnew.B_Cu))
    require(not isinstance(track, pcbnew.PCB_ARC), "Update verifier for arc tracks")
    return ("track", name, tuple(sorted([point(track.GetStart()), point(track.GetEnd())])),
            track.GetWidth(), track.GetLayer())


def copper_geometry(board):
    shapes = [pad_polygon(p, layer) for p in board.GetPads()
              if p.GetAttribute() != pcbnew.PAD_ATTRIB_NPTH
              for layer in (pcbnew.F_Cu, pcbnew.B_Cu) if p.IsOnLayer(layer)]
    for t in board.GetTracks():
        if isinstance(t, pcbnew.PCB_VIA):
            shapes.append(Point(xy(t.GetPosition())).buffer(t.GetWidth(pcbnew.F_Cu) / 2e6, resolution=128))
        else:
            shapes.append(LineString([xy(t.GetStart()), xy(t.GetEnd())]).buffer(t.GetWidth() / 2e6, resolution=128))
    return unary_union(shapes)


def drill_list(board):
    holes = []
    for pad in board.GetPads():
        size = xy(pad.GetDrillSize())
        if not size[0]:
            continue
        require(size[0] == size[1], "Update verifier for slotted drills")
        plating = "NPTH" if pad.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH else "PTH"
        holes.append((plating, size[0], *xy(pad.GetPosition())))
    for via in board.GetTracks():
        if isinstance(via, pcbnew.PCB_VIA):
            holes.append(("PTH", via.GetDrillValue() / 1e6, *xy(via.GetPosition())))
    return holes


def verify(fabrication_dir=None, panel_path=None):
    vector(0, 0)
    pcbnew.PCB_TRACK(None)
    path = panel_path or HARDWARE / "panels" / f"{NAME}.kicad_pcb"
    board = pcbnew.LoadBoard(str(path))
    manifest = json.loads(path.with_suffix(".json").read_text())
    footprints = {f.GetReference(): f for f in board.GetFootprints()}
    require(len(footprints) == len(board.GetFootprints()) == 126, "Duplicate/missing panel references")
    shape = substrate(board)
    expected_tracks, source_shapes, source_nets = [], [], {}
    report = {"footprints": len(footprints), "halves": {}, "tabs": []}
    for half in ("left", "right"):
        source_path = HARDWARE / f"{half}-logic.kicad_pcb"
        require(hashlib.sha256(source_path.read_bytes()).hexdigest() == manifest["source_boards"][half]["sha256"], "Stale panel source hash")
        source = pcbnew.LoadBoard(str(source_path))
        source_footprints = {f.GetReference(): f for f in source.GetFootprints()}
        # Keep the established reset/USB locations while matching the power
        # switch spacing along the rear edge on the two assembled halves.
        reset_ref, power_ref, controller_ref, reset_x, controller_x = (
            ("SW22", "SW51", "U1", 9.525, 38.15) if half == "left"
            else ("SW44", "SW52", "U2", 200.025, 171.5))
        reset, power, controller = [source_footprints[r] for r in (reset_ref, power_ref, controller_ref)]
        require(xy(reset.GetPosition()) == (reset_x, -9.0188), f"{half}: reset anchor moved")
        require(xy(controller.GetPosition()) == (controller_x, 11.875), f"{half}: controller/USB anchor moved")
        require(reset.GetOrientationDegrees() == 180 and controller.GetOrientationDegrees() == -90,
                f"{half}: reset/controller rotated")
        power_x, power_y = xy(power.GetPosition())
        reset_spacing = power_x - reset_x if half == "left" else reset_x - power_x
        require(abs(reset_spacing - 10.475) < 0.001 and power_y == -6.475
                and power.GetOrientationDegrees() == 180, f"{half}: power/reset spacing or orientation")
        expected_shape = transformed(substrate(source), half)
        source_shapes.append(expected_shape)
        require(shape.buffer(0.002).covers(expected_shape), f"{half}: removed original substrate")
        source_nets[half] = {panel_net(half, str(n)) for n in source.GetNetsByName() if str(n)}
        expected_tracks.extend(track_signature(t, half) for t in source.GetTracks())
        for original in source.GetFootprints():
            ref = original.GetReference()
            copy = footprints[panel_ref(half, ref)]
            require(math.dist(xy(copy.GetPosition()), transform_xy(half, *xy(original.GetPosition()))) < 1e-6, f"{half} {ref}: position")
            angle = original.GetOrientationDegrees() + (180 if half == "right" else 0)
            require(abs((copy.GetOrientationDegrees() - angle + 180) % 360 - 180) < 1e-6, f"{half} {ref}: rotation")
            require(copy.GetLayer() == original.GetLayer() and copy.GetValue() == original.GetValue(), f"{ref}: layer/value")
            require(len(copy.Pads()) == len(original.Pads()), f"{ref}: missing pads")
            copied_pads = {(p.GetNumber(), round_point(xy(p.GetPosition()))): p for p in copy.Pads()}
            require(len(copied_pads) == len(copy.Pads()), f"{ref}: duplicate pad at same position")
            for a in original.Pads():
                key = (a.GetNumber(), round_point(transform_xy(half, *xy(a.GetPosition()))))
                require(key in copied_pads, f"{ref}: missing/moved pad")
                b = copied_pads[key]
                label = f"{half} {ref} pad {a.GetNumber()}"
                require(a.GetNumber() == b.GetNumber() and b.GetNetname() == panel_net(half, a.GetNetname()), label + ": net")
                require(a.GetAttribute() == b.GetAttribute() and tuple(a.GetLayerSet().Seq()) == tuple(b.GetLayerSet().Seq()), label + ": plating/layers")
                require(xy(a.GetDrillSize()) == xy(b.GetDrillSize()), label + ": drill size")
                require(math.dist(transform_xy(half, *xy(a.GetPosition())), xy(b.GetPosition())) < 1e-6, label + ": drill/pad position")
                for layer in (pcbnew.F_Cu, pcbnew.B_Cu):
                    require(transformed(pad_polygon(a, layer), half).hausdorff_distance(pad_polygon(b, layer)) < 0.002, label + ": copper shape")
        # Independently measure all round NPTH-to-copper gaps. KiCad 9.0.9's
        # original board checks missed the inherited pad-15 clearance problem.
        copper = copper_geometry(source)
        npth_gaps = []
        for p in source.GetPads():
            if p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH and p.GetDrillSize().x == p.GetDrillSize().y:
                gap = Point(xy(p.GetPosition())).distance(copper) - p.GetDrillSize().x / 2e6
                require(gap >= 0.199, f"{half}: NPTH at {xy(p.GetPosition())} too close to copper")
                npth_gaps.append(gap)
        report["halves"][half] = {"source_footprints_verified": len(source.GetFootprints()),
                                  "source_tracks_and_vias_verified": len(source.GetTracks()),
                                  "minimum_round_npth_to_copper_mm": round(min(npth_gaps), 4),
                                  "power_to_reset_spacing_along_rear_edge_mm": round(reset_spacing, 4),
                                  "reset_and_controller_anchors_preserved": True}
    require(Counter(expected_tracks) == Counter(track_signature(t) for t in board.GetTracks()), "Changed/dropped/extra routing or via tenting")
    require(source_nets["left"].isdisjoint(source_nets["right"]), "Halves share a net")
    require({str(n) for n in board.GetNetsByName() if str(n)} == source_nets["left"] | source_nets["right"], "Unexpected panel nets")
    originals = unary_union(source_shapes)
    added = shape.difference(originals.buffer(0.002))
    tab_envelopes = [box(x - TAB_ROOT / 2, UPPER_EDGE, x + TAB_ROOT / 2, LOWER_EDGE) for x in TAB_X]
    require(unary_union(tab_envelopes).buffer(0.002).covers(added), "Substrate added outside tabs")
    # Sample the middle of every routed interval: exactly 2 mm, no material.
    for a, b in zip(TAB_X, TAB_X[1:]):
        slot = box(a + TAB_ROOT / 2 + 0.01, UPPER_EDGE + 0.002,
                   b - TAB_ROOT / 2 - 0.01, LOWER_EDGE - 0.002)
        require(shape.intersection(slot).area < 1e-7, "Blocked/non-2mm routed gap")
    copper = copper_geometry(board)
    controls = []
    for half, refs, ux in (("left", ("SW22", "SW51"), 29.05), ("right", ("SW44", "SW52"), 162.4)):
        source = pcbnew.LoadBoard(str(HARDWARE / f"{half}-logic.kicad_pcb"))
        by_ref = {f.GetReference(): f for f in source.GetFootprints()}
        for ref in refs:
            bounds = by_ref[ref].GetBoundingBox(False, False)
            x, y = xy(bounds.GetPosition()); w, h = xy(bounds.GetSize())
            controls.append(transformed(box(x, y, x + w, y + h), half))
        controls.append(transformed(box(ux, -8.925, ux + 18.2, 25.575), half))
    control_envelopes = unary_union(controls)
    for index, (x, envelope) in enumerate(zip(TAB_X, tab_envelopes), 1):
        holes = list(footprints[f"MB{index}"].Pads())
        require(len(holes) == 2 * HOLES_PER_ROW, "Missing mouse-bite drills")
        expected = {(round(x + (i - 4) * HOLE_PITCH, 6), y)
                    for i in range(HOLES_PER_ROW) for y in (UPPER_EDGE - HOLE_INSET, LOWER_EDGE + HOLE_INSET)}
        require({round_point(xy(p.GetPosition())) for p in holes} == expected, "Mouse-bite drill positions")
        for p in holes:
            require(p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH and xy(p.GetDrillSize()) == (HOLE_DIAMETER, HOLE_DIAMETER)
                    and not p.GetNetname(), "Plated/connected/wrong-size mouse bite")
            require(shape.buffer(0.002).covers(Point(xy(p.GetPosition())).buffer(HOLE_DIAMETER / 2)), "Mouse bite outside substrate")
        bite_area = unary_union([Point(xy(p.GetPosition())).buffer(HOLE_DIAMETER / 2) for p in holes] + [envelope])
        copper_gap = bite_area.distance(copper)
        control_gap = bite_area.distance(control_envelopes)
        require(copper_gap >= 2.0 and control_gap >= 3.0, "Tab too close to copper/control")
        report["tabs"].append({"reference": f"MB{index}", "x_mm": x, "holes": len(holes),
                               "copper_gap_mm": round(copper_gap, 4), "control_envelope_gap_mm": round(control_gap, 4)})
    bounds = shape.bounds
    report.update({"panel_size_mm": [round(bounds[2] - bounds[0], 4), round(bounds[3] - bounds[1], 4)],
                   "routed_gap_mm": GAP, "isolated_net_count": sum(map(len, source_nets.values())),
                   "trace_segments": sum(not isinstance(t, pcbnew.PCB_VIA) for t in board.GetTracks()),
                   "vias": sum(isinstance(t, pcbnew.PCB_VIA) for t in board.GetTracks()),
                   "original_outline_and_cutouts_preserved": True,
                   "courtyard_exception": "SW51/SW52 only: install after depanelization"})
    if fabrication_dir:
        with ZipFile(fabrication_dir / f"{NAME}.zip") as archive:
            require(archive.testzip() is None and len(archive.namelist()) == 10, "Invalid fabrication archive")
            actual_drills = []
            for plating in ("PTH", "NPTH"):
                text = archive.read(f"{NAME}-{plating}.drl").decode()
                require("METRIC" in text and "G85" not in text, "Unsupported drill format")
                tools, tool = {}, None
                for line in text.splitlines():
                    match = re.fullmatch(r"T(\d+)C([\d.]+)", line)
                    if match: tools[match[1]] = float(match[2])
                    match = re.fullmatch(r"T(\d+)", line)
                    if match: tool = match[1]
                    match = re.fullmatch(r"X(-?[\d.]+)Y(-?[\d.]+)", line)
                    if match: actual_drills.append((plating, tools[tool], float(match[1]), -float(match[2])))
            expected_drills = drill_list(board)
            require(len(expected_drills) == len(actual_drills), "Missing/extra exported drills")
            for plating, diameter, x, y in expected_drills:
                matches = [i for i, (pl, d, px, py) in enumerate(actual_drills)
                           if pl == plating and abs(d - diameter) < 1e-6 and math.dist((x, y), (px, py)) < 0.001]
                require(len(matches) == 1, "Exported drill position/plating/diameter mismatch")
                actual_drills.pop(matches[0])
            report["exported_drills_verified"] = len(expected_drills)
            report["exported_mask_via_clearance_mm"] = {}
            for layer in ("F_Mask", "B_Mask"):
                openings = mask_openings(archive.read(f"{NAME}-{layer}.gbr").decode())
                gap = min(Point(xy(v.GetPosition())).distance(openings) - v.GetWidth(pcbnew.F_Cu) / 2e6
                          for v in board.GetTracks() if isinstance(v, pcbnew.PCB_VIA))
                require(gap >= 0.249, f"Via too close to exported {layer} opening")
                report["exported_mask_via_clearance_mm"][layer] = round(gap, 4)
        with (fabrication_dir / f"{NAME}-diode-placement.csv").open() as file:
            rows = list(csv.DictReader(file))
        require(len(rows) == 48 and {r["Designator"] for r in rows} == {ref for ref in footprints if ref.startswith("D")}, "Assembly references")
        for row in rows:
            diode = footprints[row["Designator"]]
            x, y = xy(diode.GetPosition())
            require(math.dist((x, -y), (float(row["Mid X"]), float(row["Mid Y"]))) < 0.001, "Assembly position")
            require(row["Layer"] == "bottom" and abs(float(row["Rotation"]) - diode.GetOrientationDegrees()) < 0.001, "Assembly orientation")
        report["assembly_placements_verified"] = len(rows)
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fabrication-dir", type=Path)
    parser.add_argument("--panel", type=Path, help="Alternate panel for verification/regression checks")
    args = parser.parse_args()
    print(json.dumps(verify(args.fabrication_dir, args.panel), indent=2))
