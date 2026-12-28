# Phase 4.6 | When does route weighting change the design?

Run `python -m src.route_study` and inspect `results/route_study/study.csv`.
Replay the illustrative example with `python -m src.designer --case examples/harbor_study.json`.
The original crossing stays unchanged.

Use all six measured speeds from `data/delft372_series5a_resistance.csv` with
the default Delft 372 propulsion assumptions. Each slower/faster pair is a
mathematical load comparison. No claim that high speeds are suitable in port.
Preserve the two leg lengths (91.674 and 272.244 m) for fixed-distance runs.
The separate 150/30 and 30/150 second duty cycles change distance. For each
pair and motor cap set, screen both legs before either ranking. Cache demands
because mechanical caps only filter the operating points. The reference
caps are 1800 rpm, 0.15 Nm and 25 W. Torque-only raises torque to 0.20 Nm.
Quad and eightfold scale all caps. RPM-limited restores 1800 rpm on quad.
These are diagnostic limits, not measured motor curves.

15 pairs x 3 profiles x 5 cap sets = 225 cases per grid. At 81 x 81,
87 cases have feasible designs and four select different geometries.
All four represent the same harbor-heavy 2.97/4.41 kn profile under different
caps. No fixed-distance case showed savings among feasible comparisons.
Blank scores indicate infeasibility. Default crossing savings remain zero.

Torque-only harbor example, P/D 1.4 for both. At 41 x 41 the route winner
is 112 mm and saves 0.153758%. At 81 x 81 it is 112.5 mm and saves 0.154422%
against 120 mm. The Phase 4.5 local refinement confirms 0.573320 vs 0.574206
vessel shaft Wh. Cruise torque is 0.1730 and 0.1877 Nm respectively, above
the original cap. Both pitch ratios and the cruise diameter hit search bounds.
The tiny modeled difference is unresolved physically given hull interaction,
scale effects and assumed motor limits. Keep the default as the reference.

This study holds the family at B4-70. The [family comparison](phase4_7_series.md) changes a separate design variable.

---

[Project overview](../README.md) · [Documentation index](status.md) · [Terminal guide](terminal.md)
