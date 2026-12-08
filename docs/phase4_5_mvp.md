# Route designer | Phase 4.5

From the repository root on Windows with Python 3.11 and the project venv

    .\.venv\Scripts\python.exe -m pip install -r requirements-refine.txt
    .\.venv\Scripts\python.exe -m src.designer
    .\.venv\Scripts\python.exe -m src.designer --case examples/undersized_motor.json

Exit codes are 0 for a design, 1 for no sampled solution and 2 for input errors.
After pushing main run scripts/verify-mvp.ps1 to check a fresh clone, then tag
the verified commit. The script leaves its temporary clone available for review.

## Change a route

Copy examples/delft372_crossing.json to examples/my_trip.json. Edit the positive
duration_s values or per-shaft continuous mechanical caps. Run with
`--case examples/my_trip.json`. To change speeds, copy examples/delft372_propulsion.json
as well and point propulsion_case to its repo-relative path. Use only measured
speed_kn rows in data/delft372_series5a_resistance.csv. Keep the default model,
diameter range, shaft layout and B4-70 assumptions. Wake and deduction must be
in [0,1). Changing time at fixed speed changes distance. The reference inputs
must remain unchanged for regression tests.

## Read results

results/designer/<case stem>/ is replaced file by file on reruns. Use --out
with a new directory to retain comparisons. report.json stores resolved inputs,
per-leg operating points and margins, route and cruise choices, the distinct
highest torque reserve alternative within 1% if available, and scenario results.
Per-shaft power is W. Leg and crossing Wh and crossing kWh cover all shafts.
No battery or auxiliary losses are modeled. designs.csv records scores and
rejections. Counts overlap when multiple limits fail. convergence.csv records
refinement. energy.png maps the final uniform grid and near-best samples.

Both objectives use the same feasible set. The two 180 s duty cycles rescore
all feasible samples. The 14 scenario rows only rematch shortlisted geometries.
Wake, deduction, RPM and power stress values are absolute, even for edited
inputs. See phase4_4_sensitivity.md for the basis. No scenario probabilities.

## Evidence and next step

Development run, 8 December 2026. 32 tests passed. Default 3587/6807 feasible.
Route and cruise select 100.2 mm, P/D 1.4, 1.303976 Wh, 0% savings. Both duty
cycles select the same geometry. Torque headroom is 0.056% vs 6.908% for
94.5 mm at 1.316652 Wh. Undersized motor 0/6561, including 5572 cruise torque
failures. No feasible seed means no local refinement. Pitch at the upper bound,
low Reynolds effects, interaction assumptions and illustrative motor limits
remain unresolved. No physical design approval. Windows fresh clone pending.
After verification and tagging, Phase 5.1 checks a simple STEP export/import
before blade construction. Use 94.5 mm as a labeled alternative for CAD.
