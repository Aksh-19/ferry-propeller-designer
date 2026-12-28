# Phase 4.9 | Engineering feasibility

How much shaft energy does it cost to keep a chosen motor reserve? This study repeats the [six-family search](phase4_7_series.md) for the active crossing. A design must satisfy the same requirements in harbour and cruise.

## Reproduce the Delft study

Choose **Use the Delft example → Explore calculations and studies → Engineering feasibility**. Enter **5** for the minimum reserve, choose **Report only** for tip speed and skip the remaining prompts. To reproduce the unrestricted result, use **0** instead.

| Quantity | Original | With 5% minimum |
|:---|---:|---:|
| Family, P/D | B4-55, 1.4 | B4-55, 1.4 |
| Diameter | 100.6 mm | 96.5 mm |
| Cruise RPM | 1126.03 | 1193.88 |
| Cruise torque reserve | 0.0325% | 5.0480% |
| Cruise power reserve | 29.2727% | 28.7730% |
| Cruise rotational tip speed | 5.9312 m/s | 6.0324 m/s |
| Cruise thrust / expanded area | 1408.59 Pa | 1530.82 Pa |
| Total shaft energy | 1.288747 Wh | 1.297113 Wh |

The original design fails the new cruise torque requirement. The screened design uses **0.6492%** more energy. It has more torque reserve, less speed and power reserve, and greater average blade loading. Five percent is a demonstration value, with no claim of adequate safety margin.

## Calculations

Use diameter `D` in metres, rotation rate `n = RPM/60` in revolutions per second, thrust `T` in newtons per propeller and density `ρ` in kg/m³.

| Quantity | Calculation | Role |
|:---|:---|:---|
| Reserve for each motor limit | `100 × (limit − demand) / limit` | Apply one minimum percentage to RPM, torque and power individually on each leg. |
| Rotational tip speed | `π n D` | Report in m/s or enforce a supplied maximum. |
| Radial gap | `axis-to-hull distance in mm − 500 D` | Enforce the supplied minimum gap in mm. Use the nearest hull surface in the propeller plane. |
| Disc area | `A₀ = π D² / 4` | Average disc loading is `T / A₀`. |
| Expanded area | `Aₑ = (Aₑ/A₀) A₀` | Average expanded-area loading is `T / Aₑ`. |
| Cavitation number | `σₙ = (p − pᵥ) / [0.5 ρ (n D)²]` | Comparison metric using absolute static pressure at shaft depth and water vapour pressure. |

Enter pressures in absolute kPa. The code converts the difference to Pa and uses one pair for both legs. Skip this calculation when the pressures are unknown. The number alone cannot predict inception. Thrust divided by area does not measure local pressure or blade stress. Radial gap does not establish full installation clearance or immersion.

## Search and outputs

The default search checks the original motor limits. The constrained search keeps its sampled points and refines around qualifying candidates. It can therefore test a different number of points. A missing winner means no sampled design passed. A narrower feasible region may exist between samples.

Every run writes `results/engineering/<case>/study-*/report.json`. It contains inputs, limits, the original and screened choices, failed checks and per-family search records. A skipped field does not imply a pass. These reports are generated locally and excluded from Git.

The study leaves **Find the best propeller** and **Winner only** unchanged. To export the screened design, select **Generate CAD → Enter family, diameter and pitch** with the same crossing. The equivalent default-case command is

```powershell
.\.venv-cad\Scripts\python.exe -m src.candidate_cad --design B4-55 96.5 1.4
```

[Implementation](../src/engineering.py) · [Tests](../tests/test_engineering.py) · [CAD guide](phase5_cad.md) · [Documentation index](status.md)
