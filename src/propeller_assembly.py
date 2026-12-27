"""Phase 5.5: join four Phase 5.4 blades to a cylindrical hub, in mm."""
import argparse
import json
import math
from pathlib import Path
from tempfile import TemporaryDirectory

import cadquery as cq
from rich.console import Console
from rich.table import Table

from .blade_loft import DEFAULT_FRAMEWORK, check, loft
from .blade_sections import NAMES, ROOT


def assemble(blade, single=None):
    diameter = blade["design"]["diameter_mm"]
    if not math.isfinite(diameter) or diameter <= 0:
        raise ValueError("Diameter must be finite and positive")
    if single is None:
        single = loft(blade)
    hub_radius = 0.105 * diameter
    # Cover the full curved root, with an axial margin at both ends.
    root_edges = [cq.Edge.makeSpline([cq.Vector(*p) for p in blade["stations"][0][side]])
                  for side in ("face", "back")]
    root_box = cq.Compound.makeCompound(root_edges).BoundingBox()
    z_min = root_box.zmin - 0.02 * diameter
    z_max = root_box.zmax + 0.02 * diameter
    hub = cq.Solid.makeCylinder(hub_radius, z_max-z_min,
                               cq.Vector(0, 0, z_min), cq.Vector(0, 0, 1))
    count = blade.get("blades", 4)
    angles = [360*i/count for i in range(count)]
    blades = [single.rotate((0, 0, 0), (0, 0, 1), angle)
              for angle in angles]
    overlaps = [part.intersect(hub).Volume() for part in blades]
    if any(volume <= 0 for volume in overlaps):
        raise ValueError("Every blade must overlap the hub")
    assembly = hub.fuse(*blades).clean()
    check(assembly)
    bounds = assembly.BoundingBox()
    if count == 4 and not all(math.isclose(span, diameter, rel_tol=1e-4)
                              for span in (bounds.xlen, bounds.ylen)):
        raise ValueError("Assembled diameter differs from the selected design")
    return assembly, dict(
        blade_count=count, blade_angles_deg=angles, shaft_axis="Z",
        hub_diameter_mm=2*hub_radius, hub_z_min_mm=z_min, hub_z_max_mm=z_max,
        hub_length_mm=z_max-z_min, blade_hub_overlap_mm3=overlaps,
        diameter_x_mm=bounds.xlen, diameter_y_mm=bounds.ylen,
        hub_model="Cylindrical solid hub, diameter 0.21D; root axial bounds plus 0.02D at each end",
        root_model="Boolean overlap with existing r/R=0.2 blade root; sharp junction",
        source_handedness="Preserves Phase 5.3 coordinates; +Z forward; leading edge leads in +theta",
    )


def build(path, out):
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    out.mkdir(parents=True, exist_ok=True)
    report = {}
    with TemporaryDirectory(dir=out) as tmp:
        stage = Path(tmp)
        for name in NAMES:
            blade = data[name]
            solid, details = assemble(blade)
            target = stage / f"{name}_propeller.step"
            cq.exporters.export(solid, str(target))
            reopened = cq.importers.importStep(str(target)).val()
            check(reopened)
            if not math.isclose(reopened.Volume(), solid.Volume(), rel_tol=1e-5):
                raise ValueError(f"Volume changed on STEP reimport for {name}")
            bounds = reopened.BoundingBox()
            diameter = blade["design"]["diameter_mm"]
            if not all(math.isclose(span, diameter, rel_tol=1e-4)
                       for span in (bounds.xlen, bounds.ylen)):
                raise ValueError(f"STEP diameter check failed for {name}")
            report[name] = dict(design=blade["design"], **details,
                                volume_mm3=reopened.Volume(), solids=1, closed_shells=1,
                                step_reimport_verified=True)
        (stage / "assembly.json").write_text(json.dumps(report, indent=2), encoding="utf8")
        for file in stage.iterdir():
            file.replace(out / file.name)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--framework", type=Path, default=DEFAULT_FRAMEWORK)
    path = parser.parse_args().framework
    if not path.is_file():
        parser.error("Generate framework.json with python -m src.blade_twist")
    out = ROOT / "results/cad/propellers" / path.parent.name
    report = build(path, out)
    table = Table("Propeller", "Diameter (mm)", "Hub diameter (mm)", "STEP solids")
    for name, row in report.items():
        table.add_row(name, f"{row['diameter_x_mm']:.3f}",
                      f"{row['hub_diameter_mm']:.3f}", str(row["solids"]))
    console = Console()
    console.print(table)
    console.print(str(out))


if __name__ == "__main__":
    main()
