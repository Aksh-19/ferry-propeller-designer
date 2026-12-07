# Module 4.2 | Crossing energy and cruise power

Run python -m src.optimize from the repo root. Use --json for the complete ranked designs, both selections and their margins. Use --case examples/undersized_motor.json to check the empty result (exit 1). Invalid input exits 2.

The default inputs and data sources are those of docs/phase3_matching.md and docs/phase4_1_feasibility.md. The optimizer calls screen once and ranks the 10 feasible designs out of 25. Each design uses the same geometry on both legs. The cruise reference minimizes per-shaft cruise watts among the same feasible designs. Every candidate has two shafts, so vessel power gives the same ordering. Exact cruise ties prefer lower crossing energy. Remaining exact ties use ascending diameter then pitch ratio.

The route objective sums shaft count times per-shaft watts times seconds divided by 3600 across the legs. Savings equal (cruise design Wh minus route design Wh) divided by cruise design Wh. Rejected designs cannot win either objective.

## Default result

Both objectives select the 100 mm B4-70 at P/D 1.4. Harbor requires 710.4 RPM and 3.3343 W per shaft for 60 seconds. Cruise requires 1142.9 RPM and 17.8982 W per shaft for 120 seconds. Total energy is 1.30436 Wh for both shafts. Relative savings are zero. This design minimizes both legs separately on this grid, so positive duration changes alone cannot reverse its ranking at fixed speeds and constraints.

Cruise torque is 0.1495503 N m against a 0.15 N m limit, leaving 0.30 percent. The 90 mm alternative at P/D 1.4 uses 1.32953 Wh, about 1.93 percent more, and has 12.20 percent cruise torque headroom. These preliminary estimates inherit low Reynolds number and hull interaction uncertainties. The pitch limit is active.

## Verification and handoff

19 tests passed on Linux. A restricted two-design test with altered durations also checks that the objectives can diverge and that leg order is immaterial. The undersized motor produces no winner. Windows rerun pending. Next module: refine diameter and pitch within the supported range, inspect the torque boundary and plot energy and infeasible regions.
