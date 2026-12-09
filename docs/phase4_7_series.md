# Phase 4.7 | Expanded geometry search and Phase 4 scope

Use the Phase 4.5 environment. Run from the repository root.

    python -m src.series
    python -m src.series --case examples/harbor_study.json
    python -m src.series --case examples/undersized_motor.json
    python -m unittest discover -s tests

Read results/series/<case stem>/ranking.json for the resolved inputs, ranked
geometries, per-shaft operating points, motor margins and vessel energy.
The B4-70 field in the legacy case identifies the reference. Leave it unchanged.
The series command expands that reference automatically. The earlier designer
and cruise comparison remain available unchanged through src.designer.

## Decision and sources

Rank by total shaft Wh across both legs. Use two documented expanded blade
area ratios for each of three blade counts. These six combinations are a
limited sample. Since area ratios differ between blade counts, the rankings
cannot isolate the effect of blade count alone. B4-55 means four blades with
total expanded blade area equal to 55% of the swept disc area.

- [TU Delft, figure 15](https://repository.tudelft.nl/file/File_44b64174-41c6-47db-acdd-69808c5602ea?preview=1#page=74) lists the selected combinations.
- [Oosterveld and van Oossanen (1975)](https://doi.org/10.3233/ISP-1975-2225102)
  and [Carlton, Table 6.6](https://www.yumpu.com/en/document/view/11310245/651-wageningen-b-screw-series/4).
  For each KT and KQ exponent pair s,t, sum C times area_ratio^u times
  blades^v over matching rows. data/series_weights.csv stores those derived
  weights. Use -0.00142121 for KQ term 31 as in docs/phase2_open_water.md.
  The regression uses reference Reynolds number 2 million. These are modeled
  predictions with no independent experimental validation of the new families.
- Reuse examples/delft372_crossing.json, examples/delft372_propulsion.json
  and data/delft372_series5a_resistance.csv. Match thrust separately on each
  leg by vectorised bisection over the project's forward J range to 1.6.
  Screen torque, RPM and power. Search an 81 by 81 grid per family with two
  local refinements around each route minimum. The default span is 80 to
  120 mm and P/D 0.6 to 1.4. A boundary result can change with search limits.

## Results and handoff | 9 December 2026

Development run, 39 tests passed including a coefficient check and 81 B4-70
comparisons against the scalar solver. Windows rerun pending. Default crossing
21,813 feasible of 40,842. All six minima hit P/D 1.4.

| Series | Diameter mm | Shaft Wh | Torque left % |
|---|---:|---:|---:|
| B4-55 | 100.6 | 1.288747 | 0.033 |
| B3-50 | 102.25 | 1.290544 | 0.038 |
| B5-60 | 98.9 | 1.301509 | 0.025 |
| B4-70 | 100.2 | 1.303976 | 0.056 |
| B5-75 | 98.95 | 1.309221 | 0.041 |
| B3-65 | 100.9 | 1.319512 | 0.002 |

The 1.168% reduction compares best B4-55 with best B4-70 under the same
route objective. Physical ranking remains uncertain. Harbor study selects
B3-50 at 118.2 mm, P/D 1.4, 0.564667 Wh. With the 0.10 Nm motor B4-70
still fails, while B3-50, B4-55 and B5-60 have nominal passes.

## Caveats and final scope decision

4.8 and 4.9 are deferred indefinitely. Neither is required before CAD.

- 4.8 electrical energy. No measured motor efficiency map, inverter model,
  battery or auxiliary loads. Mechanical caps are illustrative. No claim
  about battery consumption, range or electrical savings.
- 4.9 engineering checks. No verified shaft location or hull clearance,
  tip-speed criterion, cavitation assessment, blade stress calculation or
  enforced operating reserve. A smaller blade area can increase blade loading.
  All six default winners have less than 0.06% torque reserve. Passing this
  numerical screen does not qualify a design for manufacture or operation.

Next is Phase 5.1, a simple STEP export and reimport check. Confirm Ansys
compatibility when campus access is available. Retain B4-70 as the reference
and B4-55 as a candidate for geometric comparison. Verify the numerical
milestone on Windows if pending. Leave existing release tags intact.
