# Phase 4.1 | Which designs can complete the route?

From the repository root, run `python -m src.feasibility` with the Phase 3 Rich dependency installed. Append --json for the full per-leg records, or --case `examples/undersized_motor.json` to demonstrate zero passes (exit 1). Invalid inputs exit 2.

The grid uses the five configured trial diameters and pitch ratios 0.6 through 1.4 in steps of 0.2. Each geometry is fixed across both legs. Each leg gets its own matched RPM using src.match_route. Every motor limit must hold on both legs. The table combines all reasons across legs. R means RPM, T torque, P power and X no forward thrust match. Rejected designs have null crossing energy. Data and assumptions follow `docs/phase3_matching.md`.

The default case has 10 passes out of 25. Cruise eliminates all 15 rejected designs. One also fails in harbor. At P/D 1.0, the 80 mm design needs 2029.3 RPM in cruise, above 1800. The 120 mm design needs 0.15850 N m, above 0.150. Intermediate diameters pass. The 0.10 N m example has zero passes on this grid. These are model predictions with illustrative motor limits and unverified clearance.

The [objective comparison](phase4_2_objectives.md) ranks the ten survivors. The [six-family search](phase4_7_series.md) can find feasible designs for the smaller motor outside this B4-70 grid.

---

[Project overview](../README.md) · [Documentation index](status.md) · [Terminal guide](terminal.md)
