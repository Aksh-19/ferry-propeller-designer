# Phase 2 | Route-point verification

Four comparisons use the original 100 mm trial's rounded cruise and harbor advance ratios (0.86295 and 0.92102). The second pitch is a controlled check at the same J. Changing pitch changes thrust; these second-pitch points are not speed-matched ferry solutions.

## Chart check

Helma (2020), Figure 1, overlays several B4-70 curve families. Inspect the green 1975 fitted torque curves. The vertical ordinate is 10KQ. Follow the selected P/D curve, locate J from the adjacent 0.1 ticks, and read on the inclined grid. The supplied visual bands are coarse hand estimates accounting for the resolution and neighbouring curves. They cannot establish percent-level accuracy. The earlier Smogeli comparison uses a different published characteristic. The source of that curve's difference cannot be uniquely diagnosed from these comparisons.
- Figure and legend: https://www.mdpi.com/2077-1312/8/3/211#fig_body_display_jmse-08-00211-f001
- Figure image: https://mdpi-res.com/jmse/jmse-08-00211/article_deploy/html/images/jmse-08-00211-g001-550.jpg

## Numerical check

Independently sum all 39 KT and 47 KQ terms of Appendix B tables B.1 and B.2, using the retrieved Chalmers transcription (https://publications.lib.chalmers.se/records/fulltext/238793/238793.pdf). Each term is C * J^s * (P/D)^t * 0.70^u * 4^v. These raw sums are saved in data/b4_70_route_anchors.csv to nine decimal places. The production calculator uses weights grouped by J and pitch exponents. The independent full-table evaluation checks grouping, pitch powers and operating-point evaluation. It shares the underlying hydrodynamic fit.

All four thrust coefficients match within numerical rounding. For torque the unadjusted Chalmers values exceed the calculator by 0.00002520 at P/D=1 or 0.00007525 at P/D=1.2, explained by the previously documented term-31 difference. The tests compare both raw-source values after that explicit adjustment, using absolute tolerance 1e-9 for the rounded fixtures. The coarser graphical check uses the chart bands instead.

| P/D | J | Calculated KT | Calculated 10KQ | Approximate chart band for 10KQ |
|---:|---:|---:|---:|---:|
| 1.0 | 0.86295 | 0.09872 | 0.19567 | 0.17 to 0.23 |
| 1.0 | 0.92102 | 0.06993 | 0.15426 | 0.13 to 0.19 |
| 1.2 | 0.86295 | 0.20039 | 0.40695 | 0.37 to 0.45 |
| 1.2 | 0.92102 | 0.17189 | 0.35878 | 0.32 to 0.40 |

## Handoff

Run the whole suite from the repository root with python -m unittest discover -s tests -v. Six test methods passed on Linux, including the four new reference points. Windows rerun is pending. No production coefficient changes were needed. Use the calculator for preliminary Phase 3 matching. The torque difference between published curves and low model-scale Reynolds number remain uncertainties when comparing energy or motor margins.

Next: solve for feasible steady RPM at each leg's required thrust, apply RPM/torque/power constraints per motor, and report why a deliberately undersized motor fails.
