"""Export shaded station samples from the existing 5.3 coordinates, in mm."""
import argparse
import json
import math
from pathlib import Path
import cadquery as cq
from .blade_sections import ROOT, NAMES

DEFAULT = ROOT / "results/cad/twist/delft372_crossing/framework.json"


def sample_solid(station):
    # Duplicate the section at +/- 0.25 mm in the radial direction.
    # Triangles join the original tabulated points without spline overshoot.
    lower, upper = [], []
    for side in ("face", "back"):
        for target, offset in ((lower,-.25),(upper,.25)):
            layer = []
            for x,y,z in station[side]:
                scale = 1 + offset/math.hypot(x,y)
                layer.append(cq.Vector(scale*x,scale*y,z))
            target.append(layer)
    faces = []
    def quad(a,b,c,d):
        for triangle in ((a,b,c),(a,c,d)):
            if (triangle[1]-triangle[0]).cross(triangle[2]-triangle[0]).Length > 1e-10:
                faces.append(cq.Face.makeFromWires(cq.Wire.makePolygon(list(triangle),close=True)))
    for i in range(len(lower[0])-1):
        j = i+1
        for layer in (lower,upper):
            a,b = layer
            quad(a[i],a[j],b[j],b[i])
        for side in (0,1):
            a,b = lower[side],upper[side]
            quad(a[i],a[j],b[j],b[i])
    solid = cq.Solid.makeSolid(cq.Shell.makeShell(faces))
    if solid.Volume()<0:
        solid = cq.Solid(solid.wrapped.Reversed())
    if not solid.isValid() or solid.Volume()<=0:
        raise ValueError("Invalid preview solid")
    return solid


def export_previews(data, folder):
    for name in NAMES:
        samples = [sample_solid(station) for station in data[name]["stations"]]
        dest = folder / f"{name}_shaded.step"
        cq.exporters.export(cq.Compound.makeCompound(samples),str(dest))
        solids = cq.importers.importStep(str(dest)).solids().vals()
        if len(solids)!=8 or not all(s.isValid() and s.Volume()>0 for s in solids):
            raise ValueError("STEP preview verification failed")
        print(f"{dest.name}: 8 valid shaded sections")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--framework",type=Path,default=DEFAULT)
    path = parser.parse_args().framework
    data = json.loads(path.read_text(encoding="utf8"))
    export_previews(data, path.parent)


if __name__=="__main__":
    main()
