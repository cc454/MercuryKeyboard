#!/usr/bin/env python3
"""Check diode placement, direct connections, and via solderability.

Requires KiCad 9 pcbnew and Python shapely. Run DRC separately for all nets.
Pass --fabrication-dir to also check the released mask Gerbers and placement CSVs.
The Gerber reader deliberately rejects geometry outside KiCad's flashed-pad format.
"""

import argparse
import csv
import json
import math
import re
from pathlib import Path
from zipfile import ZipFile

import pcbnew
from shapely.affinity import translate
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

HARDWARE = Path(__file__).resolve().parent
MIN_VIA_GAP_MM = 0.25
TOLERANCE_MM = 0.001


def require(condition, message):
    if not condition:
        raise ValueError(message)


def xy(vector):
    return vector.x / 1e6, vector.y / 1e6


def pad_polygon(pad, layer):
    polygons = pad.GetEffectivePolygon(layer)
    require(polygons.OutlineCount() == 1, "Unexpected pad geometry")
    chain = polygons.Outline(0)
    return Polygon([xy(chain.CPoint(i)) for i in range(chain.PointCount())])


def mask_openings(text):
    """Read KiCad 4.6-mm Gerber mask apertures; return their actual openings."""
    require("%FSLAX46Y46*%" in text and "%MOMM*%" in text, "Unsupported Gerber units/format")
    require("G36" not in text and "%LPC" not in text, "Unsupported mask regions/polarity")
    apertures, flashes = {}, []
    selected = None
    for line in text.splitlines():
        match = re.fullmatch(r"%ADD(\d+)(C|R|O|RoundRect),(.+)\*%", line)
        if match:
            number, shape, parameters = match.groups()
            values = [float(v) for v in parameters.split("X")]
            if shape == "C":
                require(len(values) == 1, "Unsupported aperture hole")
                geometry = Point(0, 0).buffer(values[0] / 2, resolution=128)
            elif shape == "R":
                require(len(values) == 2, "Unsupported rectangular aperture")
                width, height = values
                geometry = box(-width / 2, -height / 2, width / 2, height / 2)
            elif shape == "O":
                require(len(values) == 2, "Unsupported oval aperture")
                width, height = values
                offset = abs(width - height) / 2
                ends = [(-offset, 0), (offset, 0)] if width >= height else [(0, -offset), (0, offset)]
                geometry = LineString(ends).buffer(min(width, height) / 2, resolution=128)
            else:
                require(len(values) == 10 and values[-1] == 0, "Unsupported rounded-rectangle macro")
                corners = list(zip(values[1:-1:2], values[2:-1:2]))
                geometry = unary_union([Point(x, y) for x, y in corners]).convex_hull.buffer(values[0], resolution=128)
            apertures[number] = geometry
        elif line.startswith("%ADD"):
            raise ValueError(f"Unsupported mask aperture: {line}")
        match = re.fullmatch(r"D(\d+)\*", line)
        if match:
            selected = match[1]
        match = re.fullmatch(r"X(-?\d+)Y(-?\d+)D03\*", line)
        if match:
            flashes.append(translate(apertures[selected], int(match[1]) / 1e6, -int(match[2]) / 1e6))
        require(not re.search(r"X.*D0[12]\*", line), "Unsupported drawn mask geometry")
    require(bool(flashes), "No mask apertures found")
    return unary_union(flashes)


def verify(fabrication_dir=None):
    with (HARDWARE / "matrix.csv").open() as source:
        matrix = list(csv.DictReader(source))
    result = {}
    for half in ("left", "right"):
        board = pcbnew.LoadBoard(str(HARDWARE / f"{half}-logic.kicad_pcb"))
        footprints = {f.GetReference(): f for f in board.GetFootprints()}
        vias = [t for t in board.GetTracks() if isinstance(t, pcbnew.PCB_VIA)]
        tracks = [t for t in board.GetTracks() if not isinstance(t, pcbnew.PCB_VIA)]
        rows = [row for row in matrix if row["half"] == half]
        require(len(rows) == 24, f"{half}: expected 24 keys")
        bodies = []
        for row in rows:
            switch, diode = footprints[row["switch"]], footprints[row["diode"]]
            sx, sy = xy(switch.GetPosition())
            dx, dy = xy(diode.GetPosition())
            require(math.dist((dx - sx, dy - sy), (1.0, 3.8)) < TOLERANCE_MM, f"{half} {row['diode']}: irregular placement")
            require(diode.GetLayer() == pcbnew.B_Cu and abs(diode.GetOrientationDegrees() - 180) < 0.001, f"{half} {row['diode']}: orientation/layer")
            dp = {pad.GetNumber(): pad for pad in diode.Pads()}
            sp = {pad.GetNumber(): pad for pad in switch.Pads() if pad.GetNumber()}
            require(dp["1"].GetNetname() == "/ROW" + row["matrix_row"], f"{half}: diode cathode net")
            require(sp["2"].GetNetname() == "/COL" + row["matrix_column"], f"{half}: switch column net")
            net = sp["1"].GetNetname()
            require(dp["2"].GetNetname() == net, f"{half}: switch/diode anode net")
            local = [t for t in tracks if t.GetNetname() == net]
            require(len(local) == 1 and local[0].GetLayer() == pcbnew.B_Cu, f"{half} {row['diode']}: expected one straight back trace")
            endpoints = {xy(local[0].GetStart()), xy(local[0].GetEnd())}
            require(endpoints == {xy(sp["1"].GetPosition()), xy(dp["2"].GetPosition())}, f"{half}: local trace endpoints")
            require(not any(v.GetNetname() == net for v in vias), f"{half}: unnecessary local diode via")
            # Conservative 4.8 x 2.1 mm envelope includes the body and lands.
            bodies.append(box(dx - 2.4, dy - 1.05, dx + 2.4, dy + 1.05))

        pads = [pad for f in footprints.values() for pad in f.Pads()]
        mask_pads = []
        for pad in pads:
            for copper, mask in [(pcbnew.F_Cu, pcbnew.F_Mask), (pcbnew.B_Cu, pcbnew.B_Mask)]:
                if pad.IsOnLayer(mask):
                    # Current footprints use zero mask expansion. For changed mask
                    # rules, inspect actual Gerbers instead of approximating them.
                    require(pad.GetSolderMaskExpansion(mask) == 0, "Nonzero mask expansion: update the source geometry check")
                    mask_pads.append(pad_polygon(pad, copper))
        pad_openings = unary_union(mask_pads)
        via_rows = []
        for via in vias:
            center = Point(xy(via.GetPosition()))
            radius = via.GetWidth(pcbnew.F_Cu) / 2e6
            gap = center.distance(pad_openings) - radius
            require(gap >= MIN_VIA_GAP_MM - TOLERANCE_MM, f"{half}: via at {xy(via.GetPosition())} too close to a pad opening ({gap:.4f} mm)")
            require(all(center.distance(body) >= radius for body in bodies), f"{half}: via under diode body")
            require(via.IsTented(pcbnew.F_Cu) and via.IsTented(pcbnew.B_Cu), f"{half}: untented via")
            require(abs(via.GetDrillValue() / 1e6 - 0.3) < TOLERANCE_MM and abs(radius * 2 - 0.65) < TOLERANCE_MM, f"{half}: unexpected via size")
            via_rows.append({"x_mm": center.x, "y_mm": center.y, "net": via.GetNetname(), "pad_opening_gap_mm": round(gap, 4)})
        require(all(abs(t.GetWidth() / 1e6 - 0.25) < TOLERANCE_MM for t in tracks), f"{half}: expected 0.25 mm traces")
        summary = {
            "regular_diodes": 24, "direct_via_free_switch_connections": 24,
            "trace_segments": len(tracks), "total_trace_length_mm": round(sum(t.GetLength() / 1e6 for t in tracks), 3),
            "trace_width_mm": 0.25, "vias": len(vias),
            "minimum_via_to_pad_opening_mm": round(min(v["pad_opening_gap_mm"] for v in via_rows), 4),
            "via_locations": via_rows,
        }
        if fabrication_dir:
            with ZipFile(fabrication_dir / f"{half}-logic.zip") as archive:
                require(archive.testzip() is None, "Corrupt fabrication archive")
                mask_results = {}
                for layer in ("F_Mask", "B_Mask"):
                    openings = mask_openings(archive.read(f"{half}-logic-{layer}.gbr").decode())
                    gaps = [Point(xy(v.GetPosition())).distance(openings) - v.GetWidth(pcbnew.F_Cu) / 2e6 for v in vias]
                    require(min(gaps) >= MIN_VIA_GAP_MM - TOLERANCE_MM, f"{half}: via overlaps or approaches exported {layer} opening")
                    mask_results[layer] = round(min(gaps), 4)
                summary["exported_mask_minimum_gaps_mm"] = mask_results
            with (fabrication_dir / f"{half}-logic-diode-placement.csv").open() as source:
                placements = list(csv.DictReader(source))
            require({r["Designator"] for r in placements} == {r["diode"] for r in rows} and len(placements) == 24, f"{half}: placement reference mismatch")
            for row in placements:
                diode = footprints[row["Designator"]]
                x, y = xy(diode.GetPosition())
                require(math.dist((x, -y), (float(row["Mid X"]), float(row["Mid Y"]))) < TOLERANCE_MM, f"{half}: placement coordinates")
                require(row["Layer"] == "bottom" and abs(float(row["Rotation"]) - diode.GetOrientationDegrees()) < 0.001, f"{half}: placement orientation")
            summary["assembly_placements_verified"] = 24
        result[half] = summary
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fabrication-dir", type=Path)
    args = parser.parse_args()
    print(json.dumps(verify(args.fabrication_dir), indent=2))
