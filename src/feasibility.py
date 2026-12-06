"""Screen a diameter and pitch grid with the Phase 3 route solver."""
import argparse
import json
from pathlib import Path

from .match_route import DEFAULT_CASE, load_case, match_route

PITCHES = (0.6, 0.8, 1.0, 1.2, 1.4)
CODES = {"rpm": "R", "torque_Nm": "T", "power_W": "P",
         "no valid forward thrust match": "X"}


def screen(case, pitches=PITCHES):
    diameters = sorted(set(case["diameters"]))
    pitches = sorted(set(pitches))
    if not diameters or not pitches:
        raise ValueError("Provide at least one diameter and pitch ratio")
    return [match_route(case, d, p) for p in pitches for d in diameters]


def cell(trip):
    if trip["feasible"]:
        return "OK"
    failures = {reason for leg in trip["legs"] for reason in leg["failures"]}
    return "".join(code for reason, code in CODES.items() if reason in failures) or "?"


def display(trips):
    from rich import box
    from rich.table import Table
    from rich.text import Text
    from .terminal import make_console

    console = make_console()
    count = sum(t["feasible"] for t in trips)
    console.print(f"B4-70   |   {count} of {len(trips)} designs pass both legs", style="heading")
    grid = {(t["pitch_ratio"], t["diameter_m"]): t for t in trips}
    diameters = sorted({d for p, d in grid})
    table = Table(box=box.SIMPLE, header_style="heading")
    table.add_column("P/D", justify="right")
    for d in diameters:
        table.add_column(f"{1000*d:g} mm", justify="center")
    for pitch in sorted({p for p, d in grid}, reverse=True):
        cells = []
        for diameter in diameters:
            trip = grid[pitch, diameter]
            cells.append(Text(cell(trip), style="pass" if trip["feasible"] else "fail"))
        table.add_row(f"{pitch:.1f}", *cells)
    console.print(table)
    console.print("OK = passes both legs. Letters show all exceeded limits.")
    console.print("R = RPM   T = torque   P = power   X = no thrust match")
    if not count:
        console.print("No feasible design on this grid.", style="fail")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", type=Path, default=DEFAULT_CASE)
    parser.add_argument("--json", action="store_true", help="Include per-leg margins and rejection reasons")
    args = parser.parse_args()
    try:
        trips = screen(load_case(args.case))
    except (OSError, KeyError, ValueError, TypeError) as error:
        parser.error(str(error))
    if args.json:
        print(json.dumps(trips, allow_nan=False, indent=2))
    else:
        display(trips)
    raise SystemExit(0 if any(t["feasible"] for t in trips) else 1)
