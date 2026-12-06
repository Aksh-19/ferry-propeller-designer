# Phase 3 | Matching shaft speed to the crossing

From the repository root use Python 3.11+ with the standard library. In Windows PowerShell substitute .\.venv\Scripts\python.exe for python.

    python -m src.match_route
    python -m src.match_route --diameter-mm 100 --pitch-ratio 1.2
    python -m src.match_route --case examples/undersized_motor.json
    python -m unittest discover -s tests -v

Add --json for full precision, including distance, resistance and advance ratio. Exit 0 indicates a feasible crossing, 1 an infeasible crossing and 2 a configuration error. The undersized example should exit 1. Use load_case() once and match_route(case, diameter_m, pitch_ratio) for repeated evaluations.

## Inputs and assumptions

The default crossing points to examples/delft372_propulsion.json, which selects exact experimental rows from data/delft372_series5a_resistance.csv. Paths inside the JSON are relative to the repository root. See docs/phase1_pitch_and_hull.md for NepTech Figure 5 attribution, docs/phase1_propulsion.md for assumptions, and docs/phase2_open_water.md for the B4-70 fit. No new experimental data. The propulsion file accepts an optional density_kg_m3 (default 1000). Use the configured diameter envelope and P/D from 0.6 to 1.4. The project assumes identical direct-drive shafts with equal thrust sharing.

For each leg form VA = V(1-w) and T = R/[N(1-t)]. Bisect the advance ratio J on the forward operating branch up to 1.6. Lower J increases RPM at fixed inflow. If an operating point exceeds the forward range, retreat to a lower J. Require absolute thrust error below 1e-10 N in 60 iterations. This numerical tolerance describes solver convergence only. Convert open-water torque to shaft torque by dividing by relative rotative efficiency. Compare the required RPM, torque and power with all three continuous limits per motor. Negative margins indicate overload, with a numerical allowance of 1e-8 in each limit's units. A failed leg has no energy score and invalidates the route total.

## Results for the 100 mm model

| P/D | Leg | Required and achieved N per shaft | RPM | N m per shaft | W per shaft | Wh both shafts |
|---|---|---:|---:|---:|---:|---:|
| 1.0 | Harbor | 1.7368 | 945.6 | 0.03831 | 3.79 | 0.1265 |
| 1.0 | Cruise | 6.1579 | 1498.5 | 0.12206 | 19.15 | 1.2769 |
| 1.2 | Harbor | 1.7368 | 809.5 | 0.04125 | 3.50 | 0.1166 |
| 1.2 | Cruise | 6.1579 | 1292.6 | 0.13533 | 18.32 | 1.2212 |

Cruise hand check for P/D 1.0: V = 2.2687 m/s, VA = 2.155265 m/s, T = 11.70/1.90 = 6.1579 N. With n = 1498.5/60 rev/s, J is about 0.863. Using Q = 0.12206 N m gives 2*pi*n*Q about 19.15 W. Two shafts times 120 seconds at this power give about 1.277 Wh. The 0.10 N m motor example lacks about 0.0221 N m in cruise.

Using unrounded values, the two totals are 1.40337 and 1.33774 Wh. The higher pitch reduces predicted shaft energy by 4.68% in this pair but reduces cruise torque headroom from 0.02794 to 0.01467 N m. Hold off on a design recommendation until comparing the full grid and sensitivity. The physical diameter limit, model Reynolds effects, hull interaction and motor ratings remain provisional. Shafts exclude electrical losses and auxiliary loads.

## Verification and next step

All 12 tests passed on Linux, including duration doubling, multiple simultaneous overloads, torque-only rejection and matching both pitches at equal thrust. A separate sweep of the five trial diameters and five pitch ratios found numerical thrust matches on both legs in all 25 cases before checking motor limits. Windows rerun pending. Phase 4 should rank feasible designs by total shaft energy, compare with minimum cruise power among the same feasible set, and report ties and sensitivity.
