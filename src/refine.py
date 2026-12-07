"""Nested grid search and local refinement for the two B4-70 objectives."""
import argparse
import csv
from pathlib import Path

from .match_route import DEFAULT_CASE, ROOT, load_case, match_route
from .optimize import compare

LEVELS = (4, 20, 40, 80)
NEAR = 0.01


def geometry(trip):
    return trip["diameter_m"] * 1000, trip["pitch_ratio"]


def torque_reserve(trip, case):
    margin = min(leg["margins"]["torque_Nm"] for leg in trip["legs"])
    return 100 * margin / case["motor"]["max_torque_Nm"]


def refine(case):
    lower, upper = min(case["diameters"]), max(case["diameters"])
    if lower >= upper:
        raise ValueError("Refinement requires a nonzero diameter range.")
    cache = {}
    history = []

    def sample(x, y):
        # Integer indices on an 800-interval lattice keep all levels nested.
        key = (x, y)
        if key not in cache:
            diameter = min(upper, max(lower, round(lower + (upper - lower) * x / 800, 12)))
            cache[key] = match_route(case, diameter, (600 + y) / 1000)
        return cache[key]

    def record(label):
        result = compare(list(cache.values()))
        history.append((label, result["tested"], len(result["ranked"]), result["route"], result["cruise"]))
        return result

    for n in LEVELS:
        indices = range(0, 801, 800 // n)
        grid = [[sample(x, y) for x in indices] for y in indices]
        result = record(f"{n+1} x {n+1}")
    if result["route"]:
        for stride in (5, 1):
            centers = [key for key, trip in cache.items()
                       if trip is result["route"] or trip is result["cruise"]]
            radius = 20 if stride == 5 else 10
            for cx, cy in centers:
                for x in range(max(0, cx-radius), min(800, cx+radius)+1, stride):
                    for y in range(max(0, cy-radius), min(800, cy+radius)+1, stride):
                        sample(x, y)
            result = record(f"local {stride}/800")
    near = []
    if result["route"]:
        near = [t for t in result["ranked"] if t["total_Wh"] <= result["route"]["total_Wh"] * (1+NEAR)]
    return grid, history, result, near, list(cache.values())


def export(folder, history, trips, result, case):
    folder.mkdir(parents=True, exist_ok=True)
    with (folder / "convergence.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(["level","tested","feasible","route_mm","route_PD","route_Wh",
                         "cruise_mm","cruise_PD","baseline_trip_Wh"])
        for label, count, passed, route, cruise in history:
            row = [label, count, passed]
            for winner in (route, cruise):
                row.extend([*geometry(winner), winner["total_Wh"]] if winner else [""]*3)
            writer.writerow(row)
    with (folder / "designs.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(["diameter_mm","PD","feasible","crossing_Wh","above_best_percent",
                         "torque_reserve_percent","failures"])
        for trip in trips:
            reasons = [leg["name"] + "/" + failure for leg in trip["legs"] for failure in leg["failures"]]
            gap = reserve = None
            if trip["feasible"]:
                gap = 100 * (trip["total_Wh"] / result["route"]["total_Wh"] - 1)
                reserve = torque_reserve(trip, case)
            writer.writerow([*geometry(trip), trip["feasible"], trip["total_Wh"], gap, reserve, ", ".join(reasons)])


def main():
    from .terminal import make_console, display_route
    from .design_map import plot
    from rich.table import Table
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", type=Path, default=DEFAULT_CASE)
    parser.add_argument("--out", type=Path, default=ROOT/"results"/"refinement")
    args = parser.parse_args()
    console = make_console()
    try:
        case = load_case(args.case)
        grid, history, result, near, trips = refine(case)
        export(args.out, history, trips, result, case)
        plot(grid, result, near, case, args.out/"energy.png")
    except (ValueError, OSError, TypeError, KeyError) as error:
        parser.error(str(error))
    table = Table("Grid", "Pass / tried", "mm", "P/D", "Wh", padding=(0, 1))
    for label, count, passed, best, baseline in history:
        values = ["-", "-", "-"]
        if best:
            d, p = geometry(best)
            values = [f"{d:g}", f"{p:g}", f"{best['total_Wh']:.6f}"]
        table.add_row(label, f"{passed}/{count}", *values)
    console.print(table)
    console.print(f"Outputs: {args.out}")
    if not near:
        console.print("No feasible design in the sampled grid.", style="fail")
        return 1
    best = result["route"]
    display_route(best, console)
    if result["boundaries"]:
        console.print("Search boundary: " + ", ".join(result["boundaries"]), style="low")
    d, p = geometry(result["cruise"])
    console.print(f"Cruise choice: {d:g} mm, P/D {p:g}. Route saving: {result['saved_percent']:.5f}%")
    reserve = max(near, key=lambda t: torque_reserve(t, case))
    d, p = geometry(reserve)
    console.print(f"{len(near)} samples within 1%. Most torque headroom in this group: "
                  f"{d:g} mm, P/D {p:g}, {torque_reserve(reserve,case):.2f}% left.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
