"""Compare minimum crossing energy with minimum cruise power on one grid."""
import argparse
import json
from pathlib import Path

from .feasibility import screen
from .match_route import DEFAULT_CASE, load_case


def power(trip, name):
    return next(leg["power_W"] for leg in trip["legs"] if leg["name"] == name)


def compare(trips):
    feasible = [trip for trip in trips if trip["feasible"]]
    feasible.sort(key=lambda t: (t["total_Wh"], t["diameter_m"], t["pitch_ratio"]))
    report = dict(tested=len(trips), ranked=feasible, route=None, cruise=None,
                  saved_Wh=None, saved_percent=None, boundaries=[])
    if not feasible:
        return report
    route = feasible[0]
    # Stable min resolves exact cruise ties in favor of lower crossing energy.
    cruise = min(feasible, key=lambda t: power(t, "cruise"))
    saved = cruise["total_Wh"] - route["total_Wh"]
    for key in ("diameter_m", "pitch_ratio"):
        values = [trip[key] for trip in trips]
        if route[key] in (min(values), max(values)):
            report["boundaries"].append(key)
    report.update(route=route, cruise=cruise, saved_Wh=saved,
                  saved_percent=100 * saved / cruise["total_Wh"])
    return report


def display(report):
    from rich import box
    from rich.table import Table
    from .terminal import make_console, display_route

    console = make_console()
    ranked = report["ranked"]
    console.print(f"B4-70 | {len(ranked)} of {report['tested']} feasible", style="heading")
    if not ranked:
        console.print("No feasible design. Run src.feasibility for rejection reasons.", style="fail")
        return
    route, cruise = report["route"], report["cruise"]
    console.print(f"Route savings vs cruise: {report['saved_percent']:.3f}% "
                  f"({report['saved_Wh']:.6f} Wh)", style="heading")
    if report["boundaries"]:
        names = {"diameter_m": "diameter", "pitch_ratio": "pitch ratio"}
        console.print("Grid boundary: " + ", ".join(names[k] for k in report["boundaries"]), style="low")
    table = Table(box=box.SIMPLE, header_style="heading", padding=(0, 1))
    for title in ("mm", "P/D", "Harbor W", "Cruise W", "Trip Wh"):
        table.add_column(title, justify="right")
    for trip in ranked:
        table.add_row(f"{1000*trip['diameter_m']:g}", f"{trip['pitch_ratio']:g}",
                      f"{power(trip,'harbor'):.3f}", f"{power(trip,'cruise'):.3f}",
                      f"{trip['total_Wh']:.5f}", style="pass" if trip is route else "")
    console.print(table)
    console.print("Watts per motor | Wh for the whole vessel")
    console.print("Both objectives select this design" if route is cruise else "Route minimum",
                  style="heading")
    display_route(route, console)
    if route is not cruise:
        console.print("Cruise minimum", style="heading")
        display_route(cruise, console)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", type=Path, default=DEFAULT_CASE)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    try:
        report = compare(screen(load_case(args.case)))
    except (OSError, ValueError, TypeError, KeyError) as error:
        parser.error(str(error))
    if args.json:
        print(json.dumps(report, indent=2, allow_nan=False))
    else:
        display(report)
    raise SystemExit(0 if report["ranked"] else 1)
