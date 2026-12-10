"""Untwisted four-blade section templates. Units are mm.
Carlton, Marine Propellers and Propulsion, Table 6.5, printed pp.104-105.
https://cembercikutuphanesi.biz.tr/propeller/Marine%20Propellers%20and%20propulsion%20%28CARLTON%29%20.pdf#page=127
CSV derived for Z=4. t/D=A-4B, x/c=b/c-P*b/c for P>=0,
else b/c-P*(1-b/c). Sharp edges assumed. Face=V1, back=V1+V2
in units of maximum thickness. At r/R=.3, P=+.4 replace suspect V2
.8020 with the average of .8875 and .8933 (.8904). Verify before CFD.
"""
import argparse
import csv
import json
import math
from pathlib import Path
import cadquery as cq
from rich.console import Console
from rich.table import Table

ROOT = Path(__file__).resolve().parents[1]
DEFAULT = ROOT/"results/series/delft372_crossing/ranking.json"
NAMES = ("B4-55","B4-70")


def sections(row):
    name = row["series"]
    if name not in NAMES or row["blades"] != 4 or row["area_ratio"] != int(name[-2:])/100:
        raise ValueError("Expected a consistent B4-55 or B4-70 ranking entry")
    if not row["best"]:
        raise ValueError(f"No feasible {name} in this ranking")
    d = row["best"]["diameter_mm"]
    if not math.isfinite(d) or d<=0:
        raise ValueError("Invalid diameter")
    groups = {}
    with (ROOT/"data/b4_sections.csv").open(encoding="utf8",newline="") as stream:
        for r in csv.DictReader(stream):
            rr,k,a,td,x,f,b = map(float,r.values())
            c = k*d*row["area_ratio"]/4
            t = td*d
            g = groups.setdefault(rr,dict(r_R=rr,radius_mm=rr*d/2,chord_mm=c,
                generator_mm=a*c,tmax_mm=t,face=[],back=[]))
            g["face"].append((x*c,f*t))
            g["back"].append((x*c,b*t))
    return list(groups.values())


def wire(g):
    curves = []
    for pts in [g["face"],g["back"][::-1]]:
        curves.append(cq.Edge.makeSpline([cq.Vector(x,y,0) for x,y in pts]))
    return cq.Wire.assembleEdges(curves)


def build(path,out):
    rows = json.loads(path.read_text(encoding="utf-8-sig"))["ranking"]
    models = []
    result = {}
    for col,name in enumerate(NAMES):
        row = next((r for r in rows if r["series"]==name),None)
        if row is None:
            raise ValueError(f"Missing {name}")
        profiles = sections(row)
        result[name] = dict(design=row,sections=profiles)
        for i,g in enumerate(profiles):
            w = wire(g)
            if not w.IsClosed() or not w.isValid():
                raise ValueError("Invalid section outline")
            # Display copies only. The profile coordinates remain unshifted.
            solid = cq.Solid.extrudeLinear(w,[],cq.Vector(0,0,.5))
            models.append(solid.translate((col*55, -i*7,0)))
    out.mkdir(parents=True,exist_ok=True)
    target = out/"sections.step"
    cq.exporters.export(cq.Compound.makeCompound(models),str(target))
    check = cq.importers.importStep(str(target)).solids().vals()
    if len(check)!=16 or not all(s.isValid() and s.Volume()>0 for s in check):
        raise ValueError("STEP check failed")
    (out/"sections.json").write_text(json.dumps(result,indent=2),encoding="utf8")
    return result


def main():
    parser = argparse.ArgumentParser(description="Preview B4 blade sections")
    parser.add_argument("--ranking",type=Path,default=DEFAULT)
    path = parser.parse_args().ranking
    out = ROOT/"results/cad/sections"/path.parent.name
    if not path.is_file():
        parser.error("Run python -m src.series in the numerical environment first")
    data = build(path,out)
    table = Table("r/R","55 chord","55 t max","70 chord","70 t max",title="Flat sections (mm)")
    for a,b in zip(*(v["sections"] for v in data.values())):
        table.add_row(str(a["r_R"]),*[f"{g[k]:.3f}" for g in (a,b) for k in ("chord_mm","tmax_mm")])
    c = Console()
    c.print(table)
    c.print("STEP reopened with 16 valid preview solids. Top view: B4-55 left, B4-70 right.")
    c.print(str(out/"sections.step"))


if __name__=="__main__":
    main()
