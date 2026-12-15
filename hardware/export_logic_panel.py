#!/usr/bin/env python3
"""Export the v1.16 logic boards, two-up panel, diode assembly data and checks.

Requires kicad-cli, pcbnew, shapely and matplotlib. Build the panel first with
panelize_logic.py. Output is rejected if the panel is stale or DRC fails.
"""

import argparse
import csv
import json
from pathlib import Path
import subprocess
import tempfile
from zipfile import ZipFile, ZIP_DEFLATED

import pcbnew

from panelize_logic import HARDWARE, NAME, TAB_X
from verify_panel import drill_list, substrate, verify
from verify_routing import pad_polygon, verify as verify_routing, xy

LAYERS = "F.Cu,B.Cu,F.Mask,B.Mask,F.Silkscreen,B.Silkscreen,Edge.Cuts,B.Paste"


def run(*args):
    result = subprocess.run(args, capture_output=True, text=True)
    if result.returncode:
        raise RuntimeError(result.stdout + result.stderr)


def preview(path, output):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Circle, Polygon as PatchPolygon

    board = pcbnew.LoadBoard(str(path))
    shape = substrate(board)
    for detail in (False, True):
        fig, ax = plt.subplots(figsize=(15, 5) if detail else (10, 11.5))
        ax.add_patch(PatchPolygon(list(shape.exterior.coords), facecolor="#eef1ea", edgecolor="#243c37", linewidth=1))
        for hole in shape.interiors:
            ax.add_patch(PatchPolygon(list(hole.coords), facecolor="white", edgecolor="#243c37", linewidth=1))
        for pad in board.GetPads():
            if pad.GetAttribute() != pcbnew.PAD_ATTRIB_NPTH:
                poly = pad_polygon(pad, pcbnew.F_Cu)
                ax.add_patch(PatchPolygon(list(poly.exterior.coords), color="#b88b3d", alpha=0.7, linewidth=0))
        for track in board.GetTracks():
            if isinstance(track, pcbnew.PCB_VIA):
                ax.add_patch(Circle(xy(track.GetPosition()), track.GetWidth(pcbnew.F_Cu) / 2e6, facecolor="#b88b3d"))
            else:
                a, b = xy(track.GetStart()), xy(track.GetEnd())
                ax.plot([a[0], b[0]], [a[1], b[1]], color="#c95353" if track.GetLayer() == pcbnew.F_Cu else "#457dae", linewidth=0.55, alpha=0.8)
        for _, size, x, y in drill_list(board):
            ax.add_patch(Circle((x, y), size / 2, facecolor="white", edgecolor="#38433a", linewidth=0.35))
        for i, x in enumerate(TAB_X, 1):
            ax.annotate(f"MB{i}", (x, 76), (x, 85 if detail else 81), ha="center", fontsize=9,
                        arrowprops={"arrowstyle": "-", "lw": 0.6}, color="#825000")
        if detail:
            for x0, x1, label in [(38.7625, 45.7625, "Reset"), (46.5125, 57.5125, "Power"),
                                   (61.6875, 79.9875, "Controller / USB-C")]:
                ax.axvspan(x0, x1, color="#8899aa", alpha=0.15)
                ax.text((x0 + x1) / 2, 63.5, label, ha="center", va="top", fontsize=8,
                        bbox={"facecolor": "white", "alpha": 0.85, "edgecolor": "none", "pad": 1})
            ax.annotate("2 mm routed gap", (102, 76), (110, 68), fontsize=10,
                        arrowprops={"arrowstyle": "->", "lw": 0.8})
            ax.set_xlim(0, 141); ax.set_ylim(90, 62)
            ax.set_title("Rear-edge detail: four perforated tabs, R1 slot ends", loc="left", fontsize=14)
            filename = "panel-tabs.png"
        else:
            ax.text(36, 9, "RIGHT LOGIC · rotated 180°", ha="center", fontsize=12)
            ax.text(70, 150, "LEFT LOGIC", ha="center", fontsize=12)
            ax.set_xlim(-3, 144); ax.set_ylim(156, -4)
            ax.set_title("Mercury 48 · top-to-top logic panel\n140.624 × 152 mm · 2 mm routed gap", loc="left", fontsize=14)
            filename = "panel-preview.png"
        ax.set_aspect("equal")
        ax.set_xlabel("Panel X (mm)"); ax.set_ylabel("KiCad Y (mm)")
        fig.text(0.5, 0.015, "Common CAD view • copper: front red / back blue • separate before fitting rear switches and controllers",
                 ha="center", fontsize=9)
        fig.tight_layout(rect=(0, 0.035, 1, 1))
        fig.savefig(output / filename, dpi=180)
        plt.close(fig)


def export(output):
    output.mkdir(parents=True, exist_ok=True)
    verify()
    paths = [HARDWARE / f"{half}-logic.kicad_pcb" for half in ("left", "right")]
    paths.append(HARDWARE / "panels" / f"{NAME}.kicad_pcb")
    checks = {}
    with tempfile.TemporaryDirectory(prefix="mercury-panel-export-") as temporary:
        work = Path(temporary)
        for path in paths:
            name = path.stem
            report = work / f"{name}-drc.json"
            args = ["kicad-cli", "pcb", "drc", "--format", "json", "--severity-all", "--all-track-errors", "--exit-code-violations", "-o", str(report)]
            if name != NAME:
                args.append("--schematic-parity")
            run(*args, str(path))
            drc = json.loads(report.read_text())
            checks[name] = {"kicad_version": drc["kicad_version"], "violations": len(drc["violations"]),
                            "unconnected_items": len(drc["unconnected_items"]),
                            "schematic_parity_issues": len(drc["schematic_parity"]) if name != NAME else "not applicable: derived panel"}
            dest = work / name
            dest.mkdir()
            run("kicad-cli", "pcb", "export", "gerbers", "--no-protel-ext", "--subtract-soldermask", "--layers", LAYERS, "--output", str(dest) + "/", str(path))
            run("kicad-cli", "pcb", "export", "drill", "--excellon-separate-th", "--output", str(dest) + "/", str(path))
            files = sorted(p for p in dest.iterdir() if p.suffix in (".gbr", ".drl"))
            if len(files) != 10:
                raise ValueError("Unexpected Gerber/drill export set")
            with ZipFile(output / f"{name}.zip", "w", ZIP_DEFLATED) as archive:
                for file in files:
                    archive.write(file, file.name)
            board = pcbnew.LoadBoard(str(path))
            diodes = sorted((f for f in board.GetFootprints() if f.GetReference().startswith("D")), key=lambda f: int(f.GetReference()[1:]))
            with (output / f"{name}-diode-placement.csv").open("w", newline="") as file:
                writer = csv.writer(file, lineterminator="\n")
                writer.writerow(["Designator", "Mid X", "Mid Y", "Layer", "Rotation"])
                for diode in diodes:
                    x, y = xy(diode.GetPosition())
                    writer.writerow([diode.GetReference(), f"{x:.6f}", f"{-y:.6f}", "bottom", f"{diode.GetOrientationDegrees():.6f}"])
            if name == NAME:
                with (output / f"{name}-diode-bom.csv").open("w", newline="") as file:
                    writer = csv.writer(file, lineterminator="\n")
                    writer.writerow(["Comment", "Designator", "Footprint", "LCSC Part #"])
                    writer.writerow(["1N4148W", ",".join(f.GetReference() for f in diodes), "SOD-123", "C81598"])
    (output / "panel-verification.json").write_text(json.dumps(verify(output), indent=2) + "\n")
    (output / "routing-verification.json").write_text(json.dumps(verify_routing(output), indent=2) + "\n")
    (output / "drc-summary.json").write_text(json.dumps(checks, indent=2) + "\n")
    preview(paths[-1], output)
    print(f"Exported and checked {output}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=HARDWARE.parent / "fabrication" / "prototype-v1.16")
    export(parser.parse_args().output)
