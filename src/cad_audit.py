"""Audit the Phase 5.5 STEP files against their selected designs and sections."""
import argparse
import csv
import hashlib
import json
import math
from importlib.metadata import version
from pathlib import Path
from tempfile import TemporaryDirectory

import cadquery as cq
import numpy as np
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
from rich.console import Console
from rich.table import Table

from .blade_loft import check
from .blade_sections import DEFAULT, NAMES, ROOT, sections
from .blade_twist import PITCH_FRACTION, RAKE

STATIONS = (0.3, 0.5, 0.7, 0.9)


def require_close(label, actual, expected, tolerance):
    if not math.isfinite(actual) or abs(actual - expected) > tolerance:
        raise ValueError(f"{label}: expected {expected:.9g}, got {actual:.9g}, tolerance {tolerance:.3g}")


def nearest_point(surface, point):
    vertex = cq.Vertex.makeVertex(*point)
    distance = BRepExtrema_DistShapeShape(vertex.wrapped, surface.wrapped)
    if not distance.IsDone() or distance.NbSolution() < 1:
        raise ValueError("Could not measure distance to the STEP surface")
    p = distance.PointOnShape2(1)
    return distance.Value(), (p.X(), p.Y(), p.Z())


def measure_section(surface, station, profile, nominal_pitch, angle, tolerance, blades=4):
    radius = profile["radius_mm"]
    expected_pitch = nominal_pitch * (PITCH_FRACTION[profile["r_R"]] if blades == 4 else 1.)
    beta = math.atan2(expected_pitch, math.tau * radius)
    co, si = math.cos(angle), math.sin(angle)
    max_distance = 0.0
    endpoints = []
    # Recover section coordinates from actual nearest points on the STEP skin.
    for side in ("face", "back"):
        for index in (0, 5, 10, 15, 19):
            x, y, z = station[side][index]
            query = (co*x-si*y, si*x+co*y, z)
            distance, measured = nearest_point(surface, query)
            max_distance = max(max_distance, distance)
            require_close("Section surface distance", distance, 0, tolerance)
            mx, my, mz = measured
            local_x, local_y = co*mx+si*my, -si*mx+co*my
            measured_radius = math.hypot(local_x, local_y)
            require_close("Section radius", measured_radius, radius, tolerance)
            theta = math.atan2(local_y, local_x)
            arc = radius * theta
            axial = mz + radius * math.tan(RAKE)
            along = arc*math.cos(beta) + axial*math.sin(beta)
            ordinate = -arc*math.sin(beta) + axial*math.cos(beta)
            expected_x, expected_y = profile[side][index]
            require_close("Recovered chord coordinate", profile["generator_mm"]-along,
                          expected_x, tolerance)
            require_close("Recovered section ordinate", ordinate, expected_y, tolerance)
            if side == "face" and index in (0, 19):
                endpoints.append((arc, mz))
    delta_arc = endpoints[0][0] - endpoints[1][0]
    delta_z = endpoints[0][1] - endpoints[1][1]
    # Account for unequal face ordinates at the inner-section sharp edges.
    delta_y = profile["face"][0][1] - profile["face"][-1][1]
    measured_beta = math.atan2(delta_z, delta_arc) - math.atan2(delta_y, profile["chord_mm"])
    pitch = math.tau * radius * math.tan(measured_beta)
    chord = math.sqrt(max(0, delta_arc**2 + delta_z**2 - delta_y**2))
    require_close("Recovered pitch", pitch, expected_pitch, 10*tolerance)
    require_close("Recovered chord", chord, profile["chord_mm"], 2*tolerance)
    if pitch <= 0:
        raise ValueError("Unexpected pitch sign / handedness")
    return dict(r_R=profile["r_R"], blade_angle_deg=round(math.degrees(angle)),
                radius_mm=radius, chord_expected_mm=profile["chord_mm"], chord_measured_mm=chord,
                pitch_expected_mm=expected_pitch, pitch_measured_mm=pitch,
                max_surface_distance_mm=max_distance)


def inspect_shape(shape, row, framework, assembly):
    check(shape)
    design = row["best"]
    diameter = design["diameter_mm"]
    pitch = diameter * design["pitch_ratio"]
    tolerance = diameter * 2e-5
    for source in (framework["design"], assembly["design"]):
        for key in ("diameter_mm", "pitch_ratio"):
            require_close(f"Input design {key}", source[key], design[key], 1e-10)
    box = shape.BoundingBox()
    count = row["blades"]
    angles = [i*math.tau/count for i in range(count)]
    if count == 4:
        require_close("X diameter", box.xlen, diameter, tolerance)
        require_close("Y diameter", box.ylen, diameter, tolerance)
        require_close("X centre", (box.xmin+box.xmax)/2, 0, tolerance)
        require_close("Y centre", (box.ymin+box.ymax)/2, 0, tolerance)
    require_close("Volume versus assembly record", shape.Volume(), assembly["volume_mm3"],
                  assembly["volume_mm3"]*1e-5)
    tips = [v for v in shape.Vertices() if abs(math.hypot(v.X, v.Y)-diameter/2) <= tolerance]
    if len(tips) != count:
        raise ValueError(f"Expected {count} tip vertices, found {len(tips)}")
    for angle in angles:
        expected = cq.Vector(diameter/2*math.cos(angle), diameter/2*math.sin(angle),
                             -diameter/2*math.tan(RAKE))
        require_close("Tip position", min((v.Center()-expected).Length for v in tips), 0, tolerance)
    cylinders = [f for f in shape.Faces() if f.geomType() == "CYLINDER"]
    if not cylinders:
        raise ValueError("Cylindrical hub surface missing")
    for face in cylinders:
        require_close("Hub radius", BRepAdaptor_Surface(face.wrapped).Cylinder().Radius(),
                      .105*diameter, tolerance)
    require_close("Hub start", min(f.BoundingBox().zmin for f in cylinders),
                  assembly["hub_z_min_mm"], tolerance)
    require_close("Hub end", max(f.BoundingBox().zmax for f in cylinders),
                  assembly["hub_z_max_mm"], tolerance)
    surface = cq.Compound.makeCompound(shape.Faces())
    station_map = {g["r_R"]: g for g in framework["stations"]}
    measurements = []
    for profile in sections(row):
        if profile["r_R"] in STATIONS:
            station = station_map[profile["r_R"]]
            for angle in angles:
                measurements.append(measure_section(surface, station, profile, pitch, angle, tolerance, count))
    return dict(status="passed", design=design, length_unit="mm", solids=1, closed_shells=1,
                swept_diameter_mm=2*max(math.hypot(v.X,v.Y) for v in tips),
                blade_tip_count=len(tips), diameter_x_mm=box.xlen, diameter_y_mm=box.ylen,
                volume_mm3=shape.Volume(), hub_diameter_mm=.21*diameter,
                hub_length_mm=assembly["hub_length_mm"], coordinate_tolerance_mm=tolerance,
                sampled_surface_points=10*len(measurements),
                max_surface_distance_mm=max(m["max_surface_distance_mm"] for m in measurements),
                pitch_sign="positive dz/dtheta after removing inner-section ordinate offset",
                sections=measurements)


def dimensioned_view(shape, name, result, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.collections import PolyCollection

    vertices, indices = shape.tessellate(.08, .12)
    points = np.array([v.toTuple() for v in vertices])
    triangles = points[np.array(indices)]
    diameter = result["design"]["diameter_mm"]
    radius = diameter/2
    fig, axes = plt.subplots(1, 2, figsize=(12, 7), gridspec_kw={"width_ratios": [1.15, 1]})
    for ax, coordinates, labels in zip(axes, ((0, 1), (0, 2)), (("X (mm)", "Y (mm)"), ("X (mm)", "Z (mm)"))):
        ax.add_collection(PolyCollection(triangles[:, :, coordinates], facecolor="#adc7d6", edgecolor="none"))
        ax.autoscale_view()
        ax.set_aspect("equal")
        ax.set_xlabel(labels[0])
        ax.set_ylabel(labels[1])
        ax.axhline(0, color=".7", lw=.6, ls="--")
        ax.axvline(0, color=".7", lw=.6, ls="--")
        ax.spines[["top", "right"]].set_visible(False)
    front = axes[0]
    front.set_title("Axial view, looking along -Z")
    front.add_patch(plt.Circle((0,0), radius, fill=False, lw=.65, ls=":", color=".5"))
    y = -radius-.10*diameter
    front.annotate("", (-radius, y), (radius, y), arrowprops=dict(arrowstyle="<->", color="#24384b"))
    for x in (-radius, radius):
        front.plot([x, x], [0, y-.02*diameter], color=".5", lw=.6)
    front.text(0, y-.045*diameter, f"D = {diameter:.3f} mm", ha="center")
    front.set_ylim(y-.12*diameter, radius+.05*diameter)
    front.annotate(f"Hub diameter {result['hub_diameter_mm']:.3f} mm",
                   xy=(.105*diameter, 0), xytext=(.05, .94), textcoords="axes fraction",
                   fontsize=9, arrowprops=dict(arrowstyle="->", color="#24384b"))
    axes[1].set_title("Side view, +Z forward")
    station = next(m for m in result["sections"] if m["r_R"] == .7 and m["blade_angle_deg"] == 0)
    text = (f"{result['blade_tip_count']} blades at {360/result['blade_tip_count']:g}° spacing\nP/D = {result['design']['pitch_ratio']:.3f}\n"
            f"Pitch at 0.7R = {station['pitch_measured_mm']:.3f} mm\n"
            f"Expanded chord at 0.7R = {station['chord_measured_mm']:.3f} mm\n"
            f"Hub length = {result['hub_length_mm']:.3f} mm\nRake = 15° aft")
    fig.text(.59, .30, text, va="top", fontsize=10, linespacing=1.6)
    fig.suptitle(f"{name}  |  Phase 5 geometry audit", fontsize=17)
    fig.text(.5, .025, "Dimensions in millimetres. Cylindrical hub and sharp root junctions are modelling approximations.",
             ha="center", fontsize=9)
    fig.subplots_adjust(bottom=.30, top=.88, wspace=.32)
    fig.savefig(path, dpi=180)
    plt.close(fig)


def run(ranking_path, framework_path, assembly_dir, out):
    assembly_path = assembly_dir/"assembly.json"
    out.mkdir(parents=True, exist_ok=True)
    report_path = out/"audit.json"
    report_path.write_text(json.dumps(dict(status="running")), encoding="utf8")
    try:
        ranking = json.loads(ranking_path.read_text(encoding="utf-8-sig"))
        framework = json.loads(framework_path.read_text(encoding="utf-8-sig"))
        assembly = json.loads(assembly_path.read_text(encoding="utf-8-sig"))
        report = dict(status="passed", cadquery=version("cadquery"),
                      kernel=version("cadquery-ocp"), ansys_import="pending",
                      geometry_source_review="r/R=0.3 substituted ordinate remains unconfirmed",
                      source_sha256={}, designs={})
        inputs = [ranking_path, framework_path, assembly_path, ROOT/"data/b4_sections.csv"]
        with TemporaryDirectory(dir=out) as tmp:
            stage = Path(tmp)
            for name in NAMES:
                print(f"Auditing {name} STEP surfaces...", flush=True)
                row = next(r for r in ranking["ranking"] if r["series"] == name)
                step_path = assembly_dir/f"{name}_propeller.step"
                inputs.append(step_path)
                shape = cq.importers.importStep(str(step_path)).val()
                result = inspect_shape(shape, row, framework[name], assembly[name])
                report["designs"][name] = result
                dimensioned_view(shape, name, result, stage/f"{name}_dimensions.png")
            for source in inputs:
                report["source_sha256"][source.name] = hashlib.sha256(source.read_bytes()).hexdigest()
            with (stage/"section_checks.csv").open("w", newline="", encoding="utf8") as stream:
                fieldnames = ["series", *report["designs"][NAMES[0]]["sections"][0]]
                writer = csv.DictWriter(stream, fieldnames=fieldnames)
                writer.writeheader()
                for name, result in report["designs"].items():
                    writer.writerows(dict(series=name, **m) for m in result["sections"])
            (stage/"audit.json").write_text(json.dumps(report, indent=2), encoding="utf8")
            for file in stage.iterdir():
                if file.name != "audit.json":
                    file.replace(out/file.name)
            (stage/"audit.json").replace(report_path)
        return report
    except Exception as error:
        report_path.write_text(json.dumps(dict(status="failed", reason=str(error)), indent=2), encoding="utf8")
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ranking", type=Path, default=DEFAULT)
    parser.add_argument("--framework", type=Path)
    parser.add_argument("--assembly-dir", type=Path)
    args = parser.parse_args()
    case = args.ranking.parent.name
    framework = args.framework or ROOT/"results/cad/twist"/case/"framework.json"
    assembly = args.assembly_dir or ROOT/"results/cad/propellers"/case
    required = [args.ranking, framework, assembly/"assembly.json"]
    required.extend(assembly/f"{name}_propeller.step" for name in NAMES)
    for path in required:
        if not path.is_file():
            parser.error(f"Missing {path}. Complete the series, twist and assembly runs first.")
    out = ROOT/"results/cad/audit"/case
    report = run(args.ranking, framework, assembly, out)
    table = Table("Series", "Diameter (mm)", "Tips", "Max surface error (mm)", "CAD audit")
    for name, row in report["designs"].items():
        table.add_row(name, f"{row['diameter_x_mm']:.3f}", str(row["blade_tip_count"]),
                      f"{row['max_surface_distance_mm']:.3g}", row["status"])
    console = Console()
    console.print(table)
    console.print("Ansys import pending. Source ordinate review pending before CFD.")
    console.print(str(out))


if __name__ == "__main__":
    main()
