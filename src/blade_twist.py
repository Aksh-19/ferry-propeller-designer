"""Wrap Phase 5.2 sections onto station cylinders. Lengths in millimetres.

Pitch fractions read from UniTS, Elica isolata, B4 drawing:
https://moodle2.units.it/pluginfile.php/502431/mod_resource/content/0/cap_06%20Elica%20isolata.pdf#page=19
Coordinates: +Z forward, theta increases from +X to +Y. The leading edge
leads in +theta. Positive section ordinate points towards +Z at zero pitch.
The generator rakes 15 degrees aft, with the axis intercept chosen at z=0.
"""
import argparse
import json
import math
from pathlib import Path

import cadquery as cq
from rich.console import Console
from rich.table import Table
from .framework_preview import export_previews
from .blade_sections import DEFAULT, NAMES, ROOT, sections

PITCH_FRACTION = dict(zip((.2,.3,.4,.5,.6,.7,.8,.9),(.822,.887,.950,.992,1.,1.,1.,1.)))
RAKE = math.radians(15)


def position(x, y, radius, generator, beta):
    along = generator - x
    arc = along * math.cos(beta) - y * math.sin(beta)
    axial = along * math.sin(beta) + y * math.cos(beta) - radius * math.tan(RAKE)
    theta = arc / radius
    return (radius * math.cos(theta), radius * math.sin(theta), axial)


def transform(row):
    nominal = row["best"]["diameter_mm"] * row["best"]["pitch_ratio"]
    result = []
    for g in sections(row):
        radius = g["radius_mm"]
        pitch = nominal * (PITCH_FRACTION[g["r_R"]] if row["blades"] == 4 else 1.)
        beta = math.atan2(pitch, math.tau*radius)
        curves = {side:[position(x,y,radius,g["generator_mm"],beta) for x,y in g[side]]
                  for side in ("face","back")}
        result.append(dict(r_R=g["r_R"],radius_mm=radius,pitch_mm=pitch,
                           beta_deg=math.degrees(beta),**curves))
    return result


def wire(g):
    edges = [cq.Edge.makeSpline([cq.Vector(*p) for p in points])
             for points in (g["face"],g["back"][::-1])]
    loop = cq.Wire.assembleEdges(edges)
    if not loop.IsClosed() or not loop.isValid():
        raise ValueError("Invalid section loop")
    return loop


def build(ranking,out):
    rows = json.loads(ranking.read_text(encoding="utf-8-sig"))["ranking"]
    data = {}
    out.mkdir(parents=True,exist_ok=True)
    for name in NAMES:
        row = next((r for r in rows if r["series"]==name),None)
        if not row or not row["best"]:
            raise ValueError(f"Missing feasible design for {name}")
        stations = transform(row)
        path = out/f"{name}_framework.step"
        cq.exporters.export(cq.Compound.makeCompound([wire(g) for g in stations]),str(path))
        edges = cq.importers.importStep(str(path)).edges().vals()
        loops = cq.Wire.combine(edges)
        if len(loops)!=len(stations) or not all(w.IsClosed() and w.isValid() for w in loops):
            raise ValueError(f"STEP reimport failed for {name}")
        data[name] = dict(design=row["best"],stations=stations)
    (out/"framework.json").write_text(json.dumps(data,indent=2),encoding="utf8")
    export_previews(data, out)
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--ranking",type=Path,default=DEFAULT)
    path = parser.parse_args().ranking
    out = ROOT/"results/cad/twist"/path.parent.name
    if not path.is_file():
        parser.error("Generate the ranking with python -m src.series")
    data = build(path,out)
    table = Table("r/R","B4-55 pitch (mm)","B4-70 pitch (mm)","Angle (deg), 55 / 70")
    for a,b in zip(*(v["stations"] for v in data.values())):
        table.add_row(str(a["r_R"]),f"{a['pitch_mm']:.2f}",f"{b['pitch_mm']:.2f}",
                      f"{a['beta_deg']:.2f} / {b['beta_deg']:.2f}")
    console = Console()
    console.print(table)
    console.print(f"Verified 8 closed section loops per STEP in {out}")


if __name__=="__main__":
    main()
