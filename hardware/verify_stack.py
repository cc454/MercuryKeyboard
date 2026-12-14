#!/usr/bin/env python3
"""Read-only stack checks. Requires KiCad 9 pcbnew and Python shapely.

Run from any directory: /usr/bin/python3 hardware/verify_stack.py
The Markdown report goes to stdout; a failed check exits nonzero.
Run KiCad DRC separately to check copper and hole clearances.
"""

import csv
import math
from pathlib import Path

import pcbnew
from shapely.affinity import translate
from shapely.geometry import Point, Polygon, box

HARDWARE = Path(__file__).resolve().parent
KINDS = ("logic", "plate", "base")
TOLERANCE_MM = 0.001
# Geometry targets for this stack, not manufacturer capability limits.
MIN_WEB_MM = {"logic": 2.0, "plate": 1.25, "base": 2.0}
DRILL_MM = {"logic": 3.8, "plate": 2.3, "base": 2.3}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def xy(vector):
    return vector.x / 1e6, vector.y / 1e6


def chain_points(chain):
    return [xy(chain.CPoint(i)) for i in range(chain.PointCount())]


def outline(board):
    polygons = pcbnew.SHAPE_POLY_SET()
    require(board.GetBoardPolygonOutlines(polygons), "Invalid board outline")
    require(polygons.OutlineCount() == 1, "Expected one board outline")
    result = Polygon(
        chain_points(polygons.Outline(0)),
        [chain_points(polygons.Hole(0, i)) for i in range(polygons.HoleCount(0))],
    )
    require(result.is_valid, "Invalid board polygon")
    return result


def verify():
    with (HARDWARE / "matrix.csv").open() as source:
        matrix = list(csv.DictReader(source))
    require(len(matrix) == 48, "Expected 48 matrix entries")
    mounting_rows, key_rows, summaries = [], [], []
    key_template = None
    for half in ("left", "right"):
        boards = {
            kind: pcbnew.LoadBoard(str(HARDWARE / f"{half}-{kind}.kicad_pcb"))
            for kind in KINDS
        }
        shapes = {kind: outline(board) for kind, board in boards.items()}
        footprints = {
            kind: {f.GetReference(): f for f in board.GetFootprints()}
            for kind, board in boards.items()
        }
        for kind in KINDS:
            refs = {ref for ref in footprints[kind] if ref.startswith("H")}
            require(refs == {f"H{i}" for i in range(1, 9)}, f"{half}-{kind}: H1–H8 required")

        for ref in (f"H{i}" for i in range(1, 9)):
            positions, clearances = [], []
            for kind in KINDS:
                pads = list(footprints[kind][ref].Pads())
                require(len(pads) == 1, f"{half}-{kind} {ref}: expected one hole")
                pad = pads[0]
                require(pad.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH, f"{half}-{kind} {ref}: must be NPTH")
                require(xy(pad.GetDrillSize()) == (DRILL_MM[kind],) * 2, f"{half}-{kind} {ref}: drill size")
                position = xy(pad.GetPosition())
                positions.append(position)
                point = Point(position)
                require(shapes[kind].contains(point), f"{half}-{kind} {ref}: hole outside material")
                web = point.distance(shapes[kind].boundary) - DRILL_MM[kind] / 2
                require(web >= MIN_WEB_MM[kind], f"{half}-{kind} {ref}: insufficient web ({web:.4f} mm)")
                clearances.append(web)
            require(len(set(positions)) == 1, f"{half} {ref}: holes do not align: {positions}")
            mounting_rows.append((half, ref, *positions[0], *clearances))

        openings = [Polygon(ring) for ring in shapes["plate"].interiors]
        rows = [row for row in matrix if row["half"] == half]
        require(len(openings) == len(rows) == 24, f"{half}: expected 24 keys and plate openings")
        require(len({row["switch"] for row in rows}) == 24, f"{half}: duplicate switch reference")
        used, errors = set(), []
        logic_outer = Polygon(shapes["logic"].exterior)
        for row in rows:
            ref = row["switch"]
            center = xy(footprints["logic"][ref].GetPosition())
            nominal = float(row["x_mm"]), float(row["y_mm"])
            require(math.dist(center, nominal) < TOLERANCE_MM, f"{half} {ref}: matrix position mismatch")
            index = min(range(len(openings)), key=lambda i: openings[i].centroid.distance(Point(center)))
            require(index not in used, f"{half} {ref}: duplicate plate opening")
            used.add(index)
            opening = openings[index]
            error = opening.centroid.distance(Point(center))
            require(error < TOLERANCE_MM, f"{half} {ref}: off-center plate opening ({error} mm)")
            require(logic_outer.covers(opening), f"{half} {ref}: opening beyond logic-board perimeter")
            normalized = translate(opening, xoff=-center[0], yoff=-center[1])
            if key_template is None:
                key_template = normalized
            require(normalized.hausdorff_distance(key_template) < TOLERANCE_MM, f"{half} {ref}: different cutout shape or size")
            errors.append(error)
            key_rows.append((half, ref, *center, error))

        # The controller's four User.Drawings lines are the accepted CAD envelope.
        controller = footprints["logic"]["U1" if half == "left" else "U2"]
        lines = [g for g in controller.GraphicalItems() if isinstance(g, pcbnew.PCB_SHAPE) and g.GetLayer() == pcbnew.Dwgs_User]
        require(len(lines) == 4, f"{half}: expected four controller outline lines")
        points = [xy(endpoint) for line in lines for endpoint in (line.GetStart(), line.GetEnd())]
        xs, ys = zip(*points)
        module = box(min(xs), min(ys), max(xs), max(ys))
        require(abs(max(xs) - min(xs) - 18.2) < TOLERANCE_MM and abs(max(ys) - min(ys) - 34.5) < TOLERANCE_MM, f"{half}: controller envelope changed")
        # Outside the open controller notch, base and plate perimeter should match.
        plate_outer = Polygon(shapes["plate"].exterior)
        # Existing independently drawn perimeters have tiny differences at joins.
        require(logic_outer.buffer(0.02).covers(plate_outer), f"{half}: plate extends more than 0.02 mm beyond logic perimeter")
        profile_overhang = max(Point(point).distance(logic_outer) for point in plate_outer.exterior.coords)
        expected_base = plate_outer.difference(module.buffer(1, resolution=256))
        mismatch = expected_base.symmetric_difference(shapes["base"]).area
        require(mismatch < 0.02, f"{half}: base/plate perimeter mismatch ({mismatch} mm²)")
        # KiCad tessellates the R1 arcs; allow 0.005 mm for this approximation.
        clearance = shapes["base"].distance(module)
        require(clearance >= 0.995, f"{half}: controller/base clearance below 1 mm nominal")
        summaries.append(f"- {half.capitalize()}: 8 mounting axes aligned exactly across all three boards; 24 unique key openings aligned (largest center offset {max(errors):.7f} mm). Controller/base clearance: {clearance:.4f} mm in tessellated geometry, 1.00 mm nominal. Largest plate-outline vertex protrusion past the logic perimeter: {profile_overhang:.4f} mm.")

    report = [
        "# PCB stack alignment verification", "",
        f"Generated by `hardware/verify_stack.py` with KiCad {pcbnew.GetBuildVersion()}.", "",
        "All coordinates and distances are in mm, in the common KiCad coordinate system (Y increases downward).", "",
        *summaries, "",
        "All 48 key positions match `hardware/matrix.csv`; plate openings have matching shapes and sizes within 0.001 mm. The bases have no key openings. The plate/base outer profiles match except for the intended controller notches (polygon difference below 0.02 mm²). The independently drawn plate and logic perimeters have small existing differences at their joins; the complete plate perimeter is within 0.02 mm of the logic-board material.", "",
        "## Mounting holes", "",
        "Each row gives the common drill center on logic, plate, and base. Logic holes are Ø3.8 NPTH; plate/base holes are Ø2.3 NPTH. Web is measured from the drill edge to the closest routed perimeter or cutout, not from the hole center. Geometry targets are ≥2.00 mm on logic/base and ≥1.25 mm on plates; these are project checks, not fabrication capability limits.", "",
        "| Half | Hole | X | Y | Logic web | Plate web | Base web |",
        "| --- | --- | ---: | ---: | ---: | ---: | ---: |",
    ]
    for half, ref, x, y, logic, plate, base in mounting_rows:
        report.append(f"| {half} | {ref} | {x:.4f} | {y:.4f} | {logic:.4f} | {plate:.4f} | {base:.4f} |")
    report += ["", "## Key centers and plate openings", "",
               "One plate opening per switch; no unmatched or shared openings. Center offsets below are computed from the full cutout polygon, including its rounded corner reliefs.", "",
               "| Half | Switch | X | Y | Opening center offset |",
               "| --- | --- | ---: | ---: | ---: |"]
    for half, ref, x, y, error in key_rows:
        report.append(f"| {half} | {ref} | {x:.4f} | {y:.4f} | {error:.7f} |")
    report += ["", "These are nominal 2D CAD checks. Run KiCad DRC separately for copper and hole spacing. Screw heads, standoff height, solder protrusion, milled tolerances, and assembled fit still require a physical check.", ""]
    return "\n".join(report)


if __name__ == "__main__":
    print(verify(), end="")
