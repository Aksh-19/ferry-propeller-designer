"""Match one B4-70 to a two-leg route. Run with python -m src.match_route."""
import argparse
import csv
import json
import math
from pathlib import Path

from .open_water import open_water

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CASE = ROOT / "examples/delft372_crossing.json"


def positive(value, name):
    if type(value) not in (float, int) or not math.isfinite(value) or value <= 0:
        raise ValueError(f"{name} must be a positive finite number")
    return value


def load_case(path=DEFAULT_CASE):
    crossing = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    hull = json.loads((ROOT / crossing["propulsion_case"]).read_text(encoding="utf-8-sig"))
    if (hull["propeller_family"] != "B4-70" or hull["direct_drive"] is not True
            or hull["equal_thrust_sharing"] is not True):
        raise ValueError("Requires B4-70 with direct drive and equal thrust sharing")
    shafts = positive(hull["shafts"], "shaft count")
    if type(shafts) is not int:
        raise ValueError("Shaft count must be an integer")
    for key in ("wake_fraction", "thrust_deduction_fraction"):
        if not 0 <= hull[key] < 1:
            raise ValueError(f"{key} must lie in [0, 1)")
    positive(hull["relative_rotative_efficiency"], "relative rotative efficiency")
    motor = crossing["motor_per_shaft"]
    for key in ("max_rpm", "max_torque_Nm", "max_power_W"):
        positive(motor[key], key)
    with (ROOT / hull["resistance_csv"]).open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    data = {}
    for row in rows:
        speed = positive(float(row["speed_kn"]), "speed")
        if speed in data:
            raise ValueError("Duplicate speed in resistance data")
        data[speed] = (positive(float(row["speed_m_s"]), "speed in m/s"),
                       positive(float(row["total_resistance_N"]), "resistance"))
    for section in (crossing, hull):
        if len(section["legs"]) != 2 or {leg["name"] for leg in section["legs"]} != {"harbor", "cruise"}:
            raise ValueError("Provide exactly one harbor and one cruise leg")
    speeds = {leg["name"]: leg["speed_kn"] for leg in hull["legs"]}
    legs = []
    for leg in crossing["legs"]:
        speed = speeds[leg["name"]]
        if speed not in data:
            raise ValueError(f"{speed} kn has no measured resistance row")
        velocity, resistance = data[speed]
        legs.append(dict(name=leg["name"], duration_s=positive(leg["duration_s"], "duration"),
                         speed_m_s=velocity, resistance_N=resistance,
                         inflow_m_s=velocity * (1 - hull["wake_fraction"]),
                         required_N=resistance / (shafts * (1 - hull["thrust_deduction_fraction"]))))
    return dict(legs=legs, motor=motor, shafts=shafts, eta_r=hull["relative_rotative_efficiency"],
                density=positive(hull.get("density_kg_m3", 1000), "density"),
                diameters=hull["trial_diameters_m"])


def solve(leg, diameter, pitch, density):
    # On the forward branch, smaller J means more RPM and more thrust.
    # Keep the motor limits separate so even an excessive demand can be reported.
    low, high = 0.0, 1.6
    for _ in range(60):
        j = (low + high) / 2
        rpm = 60 * leg["inflow_m_s"] / (diameter * j)
        try:
            point = open_water(diameter_m=diameter, pitch_ratio=pitch, rpm=rpm,
                               inflow_m_s=leg["inflow_m_s"], density_kg_m3=density)
        except ValueError:
            # The high-J end can be beyond positive-thrust operation.
            high = j
            continue
        error = point.thrust_N - leg["required_N"]
        if abs(error) < 1e-10:
            return rpm, point
        if error > 0:
            low = j
        else:
            high = j
    return None


def match_route(case, diameter_m, pitch_ratio):
    positive(diameter_m, "diameter")
    if not min(case["diameters"]) <= diameter_m <= max(case["diameters"]):
        raise ValueError("Diameter outside configured trial envelope")
    if not 0.6 <= pitch_ratio <= 1.4:
        raise ValueError("Pitch ratio must be between 0.6 and 1.4")
    motor = case["motor"]
    results = []
    for leg in case["legs"]:
        row = dict(leg, distance_m=leg["speed_m_s"] * leg["duration_s"], energy_Wh=None)
        results.append(row)
        solution = solve(leg, diameter_m, pitch_ratio, case["density"])
        if solution is None:
            row["failures"] = ["no valid forward thrust match"]
            continue
        rpm, point = solution
        torque = point.torque_Nm / case["eta_r"]
        power = math.tau * rpm / 60 * torque
        margins = {"rpm": motor["max_rpm"] - rpm,
                   "torque_Nm": motor["max_torque_Nm"] - torque,
                   "power_W": motor["max_power_W"] - power}
        failures = [key for key, margin in margins.items() if margin < -1e-8]
        row.update(rpm=rpm, J=point.advance_ratio, achieved_N=point.thrust_N,
                   torque_Nm=torque, power_W=power, margins=margins, failures=failures)
        if not failures:
            row["energy_Wh"] = case["shafts"] * power * leg["duration_s"] / 3600
    feasible = all(not row["failures"] for row in results)
    total = sum(row["energy_Wh"] for row in results) if feasible else None
    return dict(diameter_m=diameter_m, pitch_ratio=pitch_ratio, legs=results,
                feasible=feasible, total_Wh=total, total_kWh=total / 1000 if feasible else None)


def display(result):
    print(f"B4-70 | {result['diameter_m']*1000:g} mm | P/D {result['pitch_ratio']:g}")
    print("Per shaft: leg    target N  actual N    RPM     N m      W     vessel Wh")
    for row in result["legs"]:
        if "rpm" not in row:
            print(row["name"], row["failures"][0])
            continue
        energy = "unavailable" if row["failures"] else f"{row['energy_Wh']:.4f}"
        print(f"           {row['name']:7} {row['required_N']:7.4f} {row['achieved_N']:9.4f}"
              f" {row['rpm']:7.1f} {row['torque_Nm']:8.5f} {row['power_W']:6.2f}   {energy}")
        m = row["margins"]
        print(f"  Remaining: {m['rpm']:+.1f} RPM, {m['torque_Nm']:+.5f} N m, {m['power_W']:+.2f} W")
        if row["failures"]:
            print("  Exceeded:", ", ".join(row["failures"]))
    if result["feasible"]:
        print(f"Vessel shaft energy: {result['total_Wh']:.4f} Wh ({result['total_kWh']:.7f} kWh)")
    else:
        print("Infeasible crossing. No energy score.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", type=Path, default=DEFAULT_CASE)
    parser.add_argument("--diameter-mm", type=float, default=100)
    parser.add_argument("--pitch-ratio", type=float, default=1)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    try:
        result = match_route(load_case(args.case), args.diameter_mm / 1000, args.pitch_ratio)
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.error(str(error))
    if args.json:
        print(json.dumps(result, indent=2, allow_nan=False))
    else:
        display(result)
    raise SystemExit(0 if result["feasible"] else 1)
