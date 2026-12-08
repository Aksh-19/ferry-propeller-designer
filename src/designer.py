"""One-command B4-70 model-scale route designer."""
import argparse
import json
from collections import Counter
from pathlib import Path

from .match_route import ROOT, DEFAULT_CASE, load_case, match_route
from .refine import refine, export, geometry, torque_reserve
from .sensitivity import cases
from .design_map import plot


def duty(trips, shafts, harbor):
    """Reweight the same feasible set at fixed speeds and 180 s total."""
    def energy(t):
        return shafts * sum(l["power_W"] * (harbor if l["name"] == "harbor"
                            else 180-harbor) for l in t["legs"]) / 3600
    best = min(trips, key=energy)
    cruise = min(trips, key=lambda t: next(l["power_W"] for l in t["legs"]
                                          if l["name"] == "cruise"))
    return dict(harbor_s=harbor, cruise_s=180-harbor, route_mm_PD=geometry(best),
                route_Wh=energy(best), cruise_mm_PD=geometry(cruise), cruise_Wh=energy(cruise))


def run(path, out):
    case = load_case(path)
    grid, history, result, near, trips = refine(case)
    export(out, history, trips, result, case)
    plot(grid, result, near, case, out/"energy.png")
    counts = Counter(l["name"]+"/"+reason for t in trips for l in t["legs"]
                     for reason in l["failures"])
    ranked = result.pop("ranked")
    best = result["route"]
    result.update(inputs=case, feasible=len(ranked), failures=dict(counts.most_common()),
                  alternative=None, scenarios=[], duty_cycles=[])
    if best:
        others = [t for t in near if t is not best]
        alt = max(others, key=lambda t: torque_reserve(t,case), default=None)
        result["alternative"] = alt
        shortlist = [best,alt] if alt else [best]
        for name,changed in cases(case):
            options = [match_route(changed,t["diameter_m"],t["pitch_ratio"]) for t in shortlist]
            selected = min((t for t in options if t["feasible"]),
                           key=lambda t:t["total_Wh"],default=None)
            result["scenarios"].append(dict(name=name, options=options,
                best_mm_PD=geometry(selected) if selected else None))
        result["duty_cycles"] = [duty(ranked,case["shafts"],h) for h in (150,30)]
    (out/"report.json").write_text(json.dumps(result,indent=2,allow_nan=False),encoding="utf8")
    return result


def display(r):
    from rich.table import Table
    from .terminal import make_console, display_route
    c = make_console()
    c.print(f"B4-70 | {r['feasible']:,} feasible / {r['tested']:,} tested",style="heading")
    for reason,n in r["failures"].items():
        c.print(f"{reason}: {n:,}")
    if not r["route"]:
        c.print("No feasible design on the sampled grid. No energy score.",style="fail")
        return
    table = Table("Choice","mm","P/D","Trip Wh","Torque left")
    for key in ("route","cruise","alternative"):
        t = r[key]
        if t:
            d,p = geometry(t)
            table.add_row(key,f"{d:g}",f"{p:g}",f"{t['total_Wh']:.6f}",
                          f"{torque_reserve(t,r['inputs']):.3f}%")
    c.print(table)
    c.print(f"Route savings vs cruise choice: {r['saved_percent']:.4f}%")
    if r["boundaries"]:
        c.print("Search boundary: "+", ".join(r["boundaries"]),style="low")
    display_route(r["route"],c)
    headings = ["Scenario","Route Wh"] + (["Alt Wh"] if r["alternative"] else [])
    s = Table(*headings,title="Fixed shortlist | vessel shaft Wh")
    for row in r["scenarios"]:
        cells = []
        for t in row["options"]:
            failures = sorted({f for l in t["legs"] for f in l["failures"]})
            cells.append("[red]"+"/".join(failures)+"[/]" if failures else f"{t['total_Wh']:.5f}")
        s.add_row(row["name"],*cells)
    c.print(s)
    for row in r["duty_cycles"]:
        d,p = row["route_mm_PD"]
        c.print(f"Full set, harbor {row['harbor_s']} s: {d:g} mm, P/D {p:g}, {row['route_Wh']:.5f} Wh")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case",type=Path,default=DEFAULT_CASE)
    parser.add_argument("--out",type=Path)
    args = parser.parse_args()
    out = args.out or ROOT/"results"/"designer"/args.case.stem
    try:
        r = run(args.case,out)
    except (ValueError,KeyError,TypeError,OSError) as e:
        parser.error(str(e))
    display(r)
    print("Results:",out)
    return 0 if r["route"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
