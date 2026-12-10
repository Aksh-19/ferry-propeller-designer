"""Smooth a blade through the Phase 5.3 sections and close its root and tip."""
import argparse
import json
import math
from pathlib import Path
from tempfile import TemporaryDirectory

import cadquery as cq
from OCP.BRep import BRep_Tool
from OCP.BRepOffsetAPI import BRepOffsetAPI_ThruSections
from rich.console import Console
from rich.table import Table

from .blade_twist import RAKE, wire
from .blade_sections import NAMES, ROOT

DEFAULT_FRAMEWORK = ROOT / "results/cad/twist/delft372_crossing/framework.json"


def loft(blade):
    radius = blade["design"]["diameter_mm"] / 2
    stations = blade["stations"]
    if [s["r_R"] for s in stations] != [i/10 for i in range(2,10)]:
        raise ValueError("Expected the eight Phase 5.3 stations in radial order")
    skin = BRepOffsetAPI_ThruSections(False, False, 1e-6)
    skin.CheckCompatibility(False)  # Both edges of every loop already share the same seam.
    skin.SetMaxDegree(3)
    for station in stations:
        skin.AddWire(wire(station).wrapped)
    tip = cq.Vertex.makeVertex(radius, 0, -radius * math.tan(RAKE))
    skin.AddVertex(tip.wrapped)
    skin.Build()
    if not skin.IsDone():
        raise ValueError("Blade loft failed")
    # The root is a curved loop. Bridge corresponding face/back curves to cap it.
    root = stations[0]
    edges = [cq.Edge.makeSpline([cq.Vector(*p) for p in root[side]]) for side in ("face","back")]
    cap = cq.Face.makeRuledSurface(*edges)
    shell = cq.Shell.makeShell([*cq.Shape.cast(skin.Shape()).Faces(),cap])
    solid = cq.Solid.makeSolid(shell)
    if solid.Volume()<0:
        solid = cq.Solid(solid.wrapped.Reversed())
    check(solid)
    return solid


def check(shape):
    solids = shape.Solids()
    if len(solids)!=1 or not shape.isValid() or shape.Volume()<=0:
        raise ValueError("Expected one valid solid with positive volume")
    shells = solids[0].Shells()
    if len(shells)!=1 or not BRep_Tool.IsClosed_s(shells[0].wrapped):
        raise ValueError("Expected one closed blade shell")


def build(path, out):
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    out.mkdir(parents=True,exist_ok=True)
    report = {}
    with TemporaryDirectory(dir=out) as tmp:
        stage = Path(tmp)
        for name in NAMES:
            blade = data[name]
            solid = loft(blade)
            target = stage / f"{name}_blade.step"
            cq.exporters.export(solid,str(target))
            reopened = cq.importers.importStep(str(target)).val()
            check(reopened)
            if not math.isclose(reopened.Volume(),solid.Volume(),rel_tol=1e-5):
                raise ValueError(f"Volume changed on reimport for {name}")
            report[name] = dict(design=blade["design"],volume_mm3=reopened.Volume(),
                                faces=len(reopened.Faces()),solids=1,closed_shells=1,
                                root_r_R=.2,tip_r_R=1.,tip_model="loft to point on raked generator")
        (stage/"loft.json").write_text(json.dumps(report,indent=2),encoding="utf8")
        for file in stage.iterdir():
            file.replace(out/file.name)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--framework",type=Path,default=DEFAULT_FRAMEWORK)
    path = parser.parse_args().framework
    if not path.is_file():
        parser.error("Generate framework.json with python -m src.blade_twist")
    out = ROOT/"results/cad/blades"/path.parent.name
    report = build(path,out)
    table = Table("Blade","Volume (mm³)","Closed shells","STEP solids")
    for name,row in report.items():
        table.add_row(name,f"{row['volume_mm3']:.2f}","1","1")
    console = Console()
    console.print(table)
    console.print(str(out))


if __name__=="__main__":
    main()
