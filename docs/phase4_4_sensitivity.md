# Phase 4.4 | Fixed propeller sensitivity

Run with the Phase 4.3 environment using `python -m src.sensitivity`.
Recreate results/sensitivity/scenarios.csv (one row per leg and design)
and torque.png. The CSV repeats vessel crossing Wh on both leg rows.
Do not sum that column. RPM, torque, power and margins are per shaft.

## Basis

Use examples/delft372_crossing.json, examples/delft372_propulsion.json and
data/delft372_series5a_resistance.csv through src.match_route. No new measurements.
Keep the two Phase 4.3 B4-70 designs fixed at P/D 1.4. Re-solve RPM for required
thrust on each leg. Rank feasible trips by total shaft Wh. A failed check
excludes the trip. Neither means both shortlisted designs fail.

Change one input at a time. The cruise drag sweep around 11.7 N probes small
errors and brackets overload. Wake and deduction independently span zero
to twice the assumed 0.05 on both legs. A 5% torque derating tests reduced
capacity. The illustrative 1200 RPM and 18 W caps deliberately fall between
the two cruise demands to expose trade-offs. The 150/30 and 30/150 second
duty cycles keep 180 seconds at unchanged speeds but cover different distances.
These are diagnostic scenarios with no assigned probabilities.

## Default run | vessel shaft Wh or failed check

| Scenario | 100.2 mm | 94.5 mm |
|---|---:|---:|
| Default | 1.30398 | 1.31665 |
| Cruise drag -10% | 1.17664 | 1.18584 |
| Cruise drag +1% | torque_Nm | 1.32991 |
| Cruise drag +5% | torque_Nm | 1.38326 |
| Cruise drag +10% | torque_Nm | torque_Nm |
| Wake 0.00 | torque_Nm | 1.37409 |
| Wake 0.10 | 1.24633 | 1.26099 |
| Deduction 0.00 | 1.23441 | 1.24519 |
| Deduction 0.10 | torque_Nm | 1.39705 |
| Torque cap -5% | torque_Nm | 1.31665 |
| RPM cap 1200 | 1.30398 | rpm |
| Power cap 18 W | 1.30398 | power_W |
| Harbor 150 s | 0.57607 | 0.57952 |
| Cruise 150 s | 1.54661 | 1.56236 |

The larger design wins whenever both pass. Bisection of cruise torque margin
over 0 to +20% resistance gives +0.064% and +8.280% respectively at 0.15 Nm.
These values describe model behavior. Their precision exceeds the physical
evidence. The smaller design offers more torque reserve at a 0.97% default
energy cost, with less speed and power reserve. Keep both for comparison.

28 tests passed in development including five sensitivity tests. Windows
verification pending. Unknowns include low Reynolds effects, hull interaction,
actual motor curves and combined disturbances. Phase 4.5 should package the
full search and report shortlist failures separately from full-grid failures.
