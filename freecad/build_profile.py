"""FreeCAD macro: build the as-built storm sewer profile as 3D solids.

Each run becomes a hollow pipe solid laid along a straight chainage axis at its
as-built inverts, with a box marking finished grade above each manhole and a
cylinder for each water main crossing. The macro then measures the vertical gap
between the storm pipe and each water main directly from the geometry, as a check
on the hand calculation in calcs/storm_acceptance.py.

Run inside FreeCAD (Macro > Macros... > Execute), or headless:

    freecadcmd freecad/build_profile.py

FreeCAD works in millimetres; all project data is in feet and inches, so every
value is converted with FT and IN below. Saves output/storm_profile.FCStd.
"""

import csv
import math
import os

import FreeCAD as App
import Part

FT = 304.8
IN = 25.4

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "project", "data")
OUT = os.path.join(ROOT, "output")


def read(name):
    with open(os.path.join(DATA, name), newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def main():
    runs = read("pipe_runs.csv")
    asb = {r["run"]: r for r in read("asbuilt_inverts.csv")}
    grades = {r["structure"]: float(r["finished_grade_ft"]) for r in read("structures.csv")}
    crossings = read("crossings.csv")

    doc = App.newDocument("StormProfile")
    doc.Comment = "Units: mm. Chainage along X from MH-1, elevation along Z (project datum)."

    x0 = 0.0
    starts = {}
    pipes = {}
    for r in runs:
        L = float(r["length_ft"]) * FT
        inv_up = float(asb[r["run"]]["asbuilt_inv_up_ft"]) * FT
        inv_dn = float(asb[r["run"]]["asbuilt_inv_dn_ft"]) * FT
        ri = float(r["id_in"]) * IN / 2
        ro = ri + float(r["wall_in"]) * IN
        drop_angle = math.degrees(math.atan2(inv_up - inv_dn, L))

        outer = Part.makeCylinder(ro, math.hypot(L, inv_up - inv_dn))
        inner = Part.makeCylinder(ri, math.hypot(L, inv_up - inv_dn))
        shell = outer.cut(inner)
        # Cylinder axis is +Z; turn it to +X, tilt down by the slope, place the
        # inside bottom (invert) at the upstream end.
        shell.rotate(App.Vector(0, 0, 0), App.Vector(0, 1, 0), 90 + drop_angle)
        shell.translate(App.Vector(x0, 0, inv_up + ri))

        obj = doc.addObject("Part::Feature", r["run"])
        obj.Shape = shell
        obj.Label2 = f"{r['material']} {r['id_in']} in"
        pipes[r["run"]] = obj
        starts[r["run"]] = x0

        for struct, x in ((r["upstream"], x0), (r["downstream"], x0 + L)):
            name = f"Grade_{struct.replace('-', '')}"
            if doc.getObject(name) is None:
                g = doc.addObject("Part::Feature", name)
                g.Shape = Part.makeBox(4 * FT, 4 * FT, 10, App.Vector(x - 2 * FT, -2 * FT,
                                                                 grades[struct] * FT))
        x0 += L

    report = []
    for c in crossings:
        run = c["run"]
        x = starts[run] + float(c["distance_from_upstream_ft"]) * FT
        bottom = float(c["utility_bottom_elev_ft"]) * FT
        wm = doc.addObject("Part::Feature", f"WaterMain_{run.replace('-', '')}")
        wm.Shape = Part.makeCylinder(4 * IN, 20 * FT, App.Vector(x, -10 * FT, bottom + 4 * IN),
                                     App.Vector(0, 1, 0))
        # Highest point of the storm pipe at the crossing chainage.
        probe = Part.makeLine(App.Vector(x, 0, bottom), App.Vector(x, 0, bottom - 20 * FT))
        hits = pipes[run].Shape.section(probe).Vertexes
        top = max(v.Point.z for v in hits)
        gap_in = (bottom - top) / IN
        report.append(f"{run} crossing at {c['distance_from_upstream_ft']} ft: "
                      f"separation {gap_in:.1f} in")

    doc.recompute()
    os.makedirs(OUT, exist_ok=True)
    doc.saveAs(os.path.join(OUT, "storm_profile.FCStd"))
    for line in report:
        App.Console.PrintMessage(line + "\n")
        print(line)


main()
