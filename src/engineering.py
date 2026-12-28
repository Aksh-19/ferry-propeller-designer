"""Phase 4.9. Optional engineering limits on the active six-family search."""
from dataclasses import asdict, dataclass
import json
import math
from pathlib import Path
from tempfile import mkdtemp

import numpy as np
from rich.table import Table

from .match_route import ROOT
from .series import families, search


@dataclass(frozen=True)
class Limits:
    reserve_pct: float = 0
    tip_m_s: float | None = None
    axis_to_hull_mm: float | None = None
    minimum_gap_mm: float | None = None
    static_kpa: float | None = None
    vapor_kpa: float | None = None

    def __post_init__(self):
        for value in asdict(self).values():
            if value is not None and (not math.isfinite(value) or value < 0):
                raise ValueError("Limits must be finite and nonnegative.")
        if self.reserve_pct >= 100 or self.tip_m_s == 0 or self.axis_to_hull_mm == 0:
            raise ValueError("Reserve must be below 100%. Speed and shaft distance must be positive.")
        if (self.axis_to_hull_mm is None) != (self.minimum_gap_mm is None):
            raise ValueError("Provide both the available radius and minimum gap.")
        if (self.static_kpa is None) != (self.vapor_kpa is None):
            raise ValueError("Provide both absolute pressures.")
        if self.static_kpa is not None and self.static_kpa <= self.vapor_kpa:
            raise ValueError("Shaft static pressure must exceed vapor pressure.")


def metrics(diameter, leg, motor):
    return {
        "tip_m_s": math.pi * diameter * leg["rpm"] / 60,
        "rpm_reserve_pct": 100 * leg["rpm_left"] / motor["max_rpm"],
        "torque_reserve_pct": 100 * leg["Nm_left"] / motor["max_torque_Nm"],
        "power_reserve_pct": 100 * leg["W_left"] / motor["max_power_W"],
    }


def checks(diameter, legs, motor, limits):
    """Scalar and vector checks share the same equations. Diameter is in metres."""
    if limits.axis_to_hull_mm is not None:
        yield "Hull gap", limits.axis_to_hull_mm - 500*diameter >= limits.minimum_gap_mm - 1e-9
    for leg in legs:
        values = metrics(diameter, leg, motor)
        if limits.reserve_pct > 0:
            for key in ("rpm", "torque", "power"):
                yield key.title()+" reserve", values[key+"_reserve_pct"] >= limits.reserve_pct - 1e-10
        if limits.tip_m_s is not None:
            yield "Tip speed", values["tip_m_s"] <= limits.tip_m_s + 1e-12


def details(row, case, limits):
    design = row["best"]
    diameter = design["diameter_mm"]/1000
    area = math.pi * diameter**2/4
    result = dict(series=row["series"], diameter_mm=design["diameter_mm"],
                  pitch_ratio=design["pitch_ratio"], total_Wh=design["total_Wh"],
                  disc_m2=area, expanded_m2=area*row["area_ratio"], legs=[])
    if limits.axis_to_hull_mm is not None:
        result["gap_mm"] = limits.axis_to_hull_mm - design["diameter_mm"]/2
    failures = set()
    for leg in design["legs"]:
        values = metrics(diameter, leg, case["motor"])
        values.update(name=leg["name"], rpm=leg["rpm"], thrust_N=leg["achieved_N"],
                      disc_loading_pa=leg["achieved_N"]/area,
                      expanded_loading_pa=leg["achieved_N"]/result["expanded_m2"])
        if limits.static_kpa is not None:
            nd = diameter*leg["rpm"]/60
            values["sigma_n"] = (limits.static_kpa-limits.vapor_kpa)*1000/(.5*case["density"]*nd**2)
        for label, passed in checks(diameter, [leg], case["motor"], limits):
            if not passed:
                failures.add(label if label == "Hull gap" else leg["name"]+" "+label.lower())
        result["legs"].append(values)
    result["failed_limits"] = sorted(failures)
    return result


def study(case, limits):
    def screen(diameter, legs):
        accepted = np.ones_like(diameter, dtype=bool)
        for _, passed in checks(diameter, legs, case["motor"], limits):
            accepted &= passed
        return accepted

    baseline, constrained = [], []
    for key, terms in families().items():
        grid = {}
        baseline.append(search(case, key, terms, reference_grid=grid))
        constrained.append(search(case, key, terms, screen=screen, reference_grid=grid))

    def winner(rows):
        best = min((r for r in rows if r["best"]), key=lambda r:r["best"]["total_Wh"], default=None)
        return details(best, case, limits) if best else None

    return dict(inputs=case, limits=asdict(limits), original=winner(baseline),
                screened=winner(constrained), families=constrained)


def display(report, console):
    original, selected = report["original"], report["screened"]
    if not original:
        console.print("No sampled design meets the original motor limits on both legs.")
        return
    designs = [("Original", original)]
    if selected and selected != original:
        designs.append(("Screened", selected))
    for label, design in designs:
        console.print(f"{label} | {design['series']}  {design['diameter_mm']:g} mm  "
                      f"P/D {design['pitch_ratio']:g}  {design['total_Wh']:.6f} Wh", style="heading")
        table = Table("Per shaft", *[leg["name"].title() for leg in design["legs"]])
        for field, title in (("rpm","Shaft RPM"), ("tip_m_s","Tip speed (m/s)"),
                             ("rpm_reserve_pct","Speed reserve (%)"), ("torque_reserve_pct","Torque reserve (%)"),
                             ("power_reserve_pct","Power reserve (%)"), ("disc_loading_pa","Thrust / disc area (Pa)"),
                             ("expanded_loading_pa","Thrust / expanded area (Pa)"), ("sigma_n","Cavitation number")):
            if field in design["legs"][0]:
                table.add_row(title, *[f"{leg[field]:.4f}" for leg in design["legs"]])
        console.print(table)
        if "gap_mm" in design:
            console.print(f"Radial hull gap: {design['gap_mm']:.3f} mm")
        if design["failed_limits"]:
            console.print("Outside your limits: "+", ".join(design["failed_limits"]), style="low")
    if selected is None:
        console.print("No sampled design meets all selected limits on both legs.", style="low")
    elif selected == original:
        console.print("The original winner meets the selected limits.")
    else:
        change = 100*(selected["total_Wh"]/original["total_Wh"]-1)
        console.print(f"Change in trip shaft energy: {change:+.4f}%")
    console.print("Loading is an area average. This study does not certify strength or cavitation safety.")
    if report["limits"]["static_kpa"] is None:
        console.print("Cavitation number skipped.")
    if report["limits"]["axis_to_hull_mm"] is None:
        console.print("Hull clearance unchecked.")
    if report["limits"]["tip_m_s"] is None:
        console.print("Tip speed reported without a limit.")


def interactive(path, case, console, number, menu):
    console.print("The study searches all six families on both legs. Enter accepts the default.")
    reserve = number("Minimum unused percentage of each motor limit (RPM, torque and power)",
                     0, 0, math.nextafter(100, 0), include_low=True)
    tip = gap = radius = static = vapor = None
    if menu("Tip speed", ["Report only", "Set a maximum"], 1):
        tip = number("Maximum rotational tip speed in m/s", None)
    if menu("Hull clearance", ["Skip", "Enter installation dimensions"], 1):
        radius = number("Shortest shaft-axis to hull distance in the propeller plane (mm)", None)
        gap = number("Minimum required tip gap (mm)", 0, include_low=True)
    if menu("Cavitation number", ["Skip", "Enter one pressure pair for both legs"], 1):
        console.print("Use one pair of pressures representative of both legs.")
        static = number("Absolute static pressure at shaft depth (kPa)", None)
        vapor = number("Water vapor pressure at operating temperature (kPa)", None,
                       high=math.nextafter(static, 0))
    limits = Limits(reserve, tip, radius, gap, static, vapor)
    report = study(case, limits)
    display(report, console)
    root = ROOT/"results/engineering"/path.stem
    root.mkdir(parents=True, exist_ok=True)
    folder = mkdtemp(prefix="study-", dir=root)
    target = Path(folder)/"report.json"
    target.write_text(json.dumps(report, indent=2, allow_nan=False), encoding="utf8")
    console.print(f"Saved under {target.relative_to(ROOT)}")
