"""Forward open-water calculation for a four-bladed Wageningen B4-70 propeller."""
import argparse
import csv
from dataclasses import asdict, dataclass
from functools import lru_cache
import json
import math
from pathlib import Path


@lru_cache(maxsize=1)
def _terms():
    path = Path(__file__).resolve().parents[1] / "data" / "b4_70_weights.csv"
    with path.open(encoding="utf-8", newline="") as stream:
        return tuple((r["quantity"], int(r["J_exponent"]), int(r["pitch_ratio_exponent"]),
                      float(r["weight"])) for r in csv.DictReader(stream))


@dataclass(frozen=True)
class OpenWaterResult:
    advance_ratio: float
    thrust_coefficient: float
    torque_coefficient: float
    thrust_N: float
    torque_Nm: float
    shaft_power_W: float
    open_water_efficiency: float


def open_water(*, diameter_m, pitch_ratio, rpm, inflow_m_s, density_kg_m3=1000.0):
    """Return per-propeller results using the reference-Reynolds-number fit."""
    inputs = (diameter_m, pitch_ratio, rpm, inflow_m_s, density_kg_m3)
    if not all(math.isfinite(x) for x in inputs):
        raise ValueError("All inputs must be finite.")
    if min(diameter_m, rpm, density_kg_m3) <= 0 or inflow_m_s < 0:
        raise ValueError("Diameter, RPM and density must be positive, and inflow nonnegative.")
    if not 0.6 <= pitch_ratio <= 1.4:
        raise ValueError("Project pitch ratio range is 0.6 through 1.4.")
    n = rpm / 60
    j = inflow_m_s / (n * diameter_m)
    if j > 1.6:
        raise ValueError("Advance ratio exceeds the project's chart limit of 1.6.")
    coeff = {"KT": 0.0, "KQ": 0.0}
    for kind, s, t, weight in _terms():
        coeff[kind] += weight * j**s * pitch_ratio**t
    kt, kq = coeff["KT"], coeff["KQ"]
    if min(kt, kq) <= 0:
        raise ValueError("Outside the forward motoring range: nonpositive thrust or torque.")
    thrust = kt * density_kg_m3 * n**2 * diameter_m**4
    torque = kq * density_kg_m3 * n**2 * diameter_m**5
    power = 2 * math.pi * n * torque
    efficiency = thrust * inflow_m_s / power
    if efficiency > 1:
        raise ValueError("Fit gives efficiency above one at this operating point.")
    return OpenWaterResult(j, kt, kq, thrust, torque, power, efficiency)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for flag in ("diameter-m", "pitch-ratio", "rpm", "inflow-m-s"):
        parser.add_argument("--" + flag, type=float, required=True)
    parser.add_argument("--density-kg-m3", type=float, default=1000.)
    try:
        result = open_water(**vars(parser.parse_args()))
    except ValueError as error:
        parser.error(str(error))
    print(json.dumps(asdict(result), indent=2))
