"""Generate and reopen a millimetre STEP reference sleeve for Phase 5.1."""
import json
import math
from pathlib import Path
from importlib.metadata import version

import cadquery as cq
from rich.console import Console
from rich.table import Table

OUT = Path(__file__).resolve().parents[1]/"results"/"cad"/"check"


def sleeve(outer=30., bore=10., length=20.):
    if not (0 < bore < outer and length > 0 and all(map(math.isfinite,(outer,bore,length)))):
        raise ValueError("Expected a positive length and 0 < bore < outside diameter")
    return cq.Workplane("XY").circle(outer/2).circle(bore/2).extrude(length)


def inspect(model):
    solids = model.solids().vals()
    if len(solids) != 1 or not solids[0].isValid():
        raise ValueError("Expected one valid solid")
    solid = solids[0]
    box = solid.BoundingBox()
    diameters = sorted({round(2*e.radius(),6) for e in solid.Edges() if e.geomType()=="CIRCLE"})
    if len(diameters)!=2:
        raise ValueError("Expected two distinct circular diameters")
    values = dict(outer_mm=diameters[1],bore_mm=diameters[0],length_mm=box.zlen,
                  width_mm=box.xlen,height_mm=box.ylen,volume_mm3=solid.Volume())
    expected = (30,10,20,30,30,4000*math.pi)
    for (key,v),target in zip(values.items(),expected):
        if not math.isclose(v,target,rel_tol=1e-8,abs_tol=1e-5):
            raise ValueError(f"{key} expected {target}, got {v}")
    return values


def run(folder=OUT):
    folder.mkdir(parents=True,exist_ok=True)
    step = folder/"reference_sleeve.step"
    model = sleeve()
    before = inspect(model)
    cq.exporters.export(model,str(step),exportType="STEP")
    after = inspect(cq.importers.importStep(str(step)))
    report = dict(cadquery=version("cadquery"),kernel_package=version("cadquery-ocp"),
                  step=step.name,original=before,reopened=after,valid_solids=1,
                  ansys_import="pending")
    (folder/"check.json").write_text(json.dumps(report,indent=2),encoding="utf8")
    return report


if __name__ == "__main__":
    report = run()
    table = Table("Measurement","Original","Reopened", title="Reference sleeve | STEP")
    for key,v in report["original"].items():
        table.add_row(key,f"{v:.5f}",f"{report['reopened'][key]:.5f}")
    c = Console()
    c.print(table)
    c.print("PASS | One valid solid. Ansys import pending.",style="green")
    c.print(str(OUT/report["step"]))
