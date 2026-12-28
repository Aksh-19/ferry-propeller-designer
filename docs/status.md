# Project status

## Phase 0 | Windows setup

- Initial GitHub commit verified from Windows: edcb730218b0f737d0439e8acee7af6a7099237a.
  Local main and remote HEAD matched. The working tree was clean.
- Windows PowerShell 5.1.26100.10068, Git 2.50.1.windows.1, Python 3.11.9.
- Local environment check passed. The executable was inside the repository's
  .venv, sys.prefix differed from sys.base_prefix, and pip 24.0 resolved inside
  that environment. Git ignored .venv/pyvenv.cfg and reported a clean tree.
- Hardware reported by Windows: Intel Core Ultra 7 155H, 15.4 GiB RAM,
  395.2 GiB free on C: at setup.
- Decisions: public repository, MIT for original code, standard-library-only
  Phase 0. Numerical MVP through Phase 4 before CAD and CFD.
- Ansys installation is deferred until university Wi-Fi is available.
  Fluent version and license checkout remain unverified.

## Data and open decisions

The roadmap lists candidate references. No coefficient table or resistance
dataset has been acquired or verified. Propeller area ratio, hull scale,
shaft arrangement, route speeds and motor envelope remain open.

## Resume here

Phase 0 passed on Windows at setup commit 7cd82129fbf23f2711725ef39d178e787caca8ec.
A fresh clone of GitHub main matched that commit. Python 3.11.9 recreated
the virtual environment, the README check passed, and the clone stayed clean.

Begin Phase 1 by
locating the original Wageningen B-series thrust and torque coefficient
tables. Record the source, table/page, coefficient conventions, valid
ranges and redistribution terms before transcribing values.

Phase 1 checkpoint: See docs/phase1_trial_propeller.md for the verified thrust balance and preliminary RPM, torque and power estimates. Next: choose the continuous motor limits and leg durations.

Phase 1 motor and crossing example recorded in docs/phase1_motor_and_crossing.md. Next: Phase 2 open-water calculator.

Phase 2 calculator and Windows tests passed. See docs/phase2_open_water.md. Next: verify torque near both route operating points and check a second pitch ratio.

Phase 2 route and second-pitch checks passed on Windows. See docs/phase2_route_verification.md. Next: Phase 3 RPM matching and motor limits.

Phase 3 complete. RPM matching, motor feasibility and crossing energy implemented. 12 tests passed on Windows. See docs/phase3_matching.md. Next: Phase 4 optimization.

Phase 4.1 complete. 25 candidates evaluated, 10 feasible. All 16 tests passed on Windows. Next: Module 4.2 energy optimization.

Phase 4.2 complete. Both objectives selected 100 mm P/D 1.4. Torque headroom 0.30%. All 19 tests passed on Windows. Next: grid refinement and heatmaps.

## Phase 4.3 - Design space refinement
- Evaluated 6,807 geometries, 3,587 feasible.
- Minimum energy design: 100.2 mm, P/D 1.4.
- Crossing shaft energy: 1.303976 Wh.
- Alternative: 94.5 mm with 6.91% torque headroom.
- 23 automated tests passed.
- Pitch optimum remains at upper search boundary.
- Next: Phase 4.4 sensitivity and robustness analysis.
- See docs/phase4_3_refinement.md for details.

## Phase 4.4 - Sensitivity and robustness analysis
- Evaluated two fixed designs across 14 scenarios.
- 100.2 mm torque overload threshold: +0.064% cruise resistance.
- 94.5 mm torque overload threshold: +8.280% cruise resistance.
- Smaller design offers greater torque reserve at 0.97% additional energy.
- Both candidates retained for comparison.
- 28 automated tests passed.
- Motor limits and hull interaction remain provisional.
- Next: Phase 4.5 numerical MVP consolidation.
- See docs/phase4_4_sensitivity.md for detailed findings.

## Phase 4.5 - Numerical MVP
- Integrated numerical designer implemented.
- Primary command: python -m src.designer
- 6807 candidates evaluated, 3587 feasible.
- Route optimum: 100.2 mm, P/D 1.4.
- Alternative: 94.5 mm, P/D 1.4.
- Crossing shaft energy: 1.303976 Wh.
- Cruise baseline savings: 0%.
- Undersized motor correctly returns no feasible design.
- 32 automated tests passed.
- Sensitivity analysis and machine-readable outputs integrated.
- Model-scale hydrodynamic and motor assumptions remain provisional.
- Next: Phase 5.1 CAD backend and STEP verification.
- See docs/phase4_5_mvp.md for usage and limitations.

## Phase 4.6 - Route differentiation study
- Evaluated 225 operating scenarios at two grid resolutions.
- 87 feasible scenarios on the finer grid.
- Four scenarios produced different route and cruise winners.
- Harbor-heavy example with 0.20 Nm motor:
  Route optimum: 112.5 mm, P/D 1.4.
  Cruise optimum: 120 mm, P/D 1.4.
  Modelled energy savings: 0.154422%.
- Original reference crossing savings remain zero.
- Improvement is numerically repeatable but physically unverified.
- 35 automated tests passed.
- See docs/phase4_6_route_study.md for methodology.
- Next: Phase 5.1 CAD backend and STEP verification.

## Phase 4.7 - Expanded geometric optimisation
- Final numerical module before CAD.
- Six Wageningen B-series configurations implemented.
- Optimisation includes diameter, pitch ratio, blade count
  and expanded blade area ratio.
- 40842 geometries evaluated, 21813 feasible.
- Default winner: B4-55, 100.6 mm, P/D 1.4.
- Crossing shaft energy: 1.288747 Wh.
- Modelled reduction relative to B4-70: 1.168%.
- Original B4-70 reference retained.
- 39 automated tests passed.
- Phase 4.8 and 4.9 deferred as documented limitations.
- Numerical scope frozen.
- See docs/phase4_7_series.md for sources and caveats.
- Next: Phase 5.1 CAD backend and STEP verification.

## Phase 5.1 - CAD environment
- Selected CadQuery 2.6.1 for parametric CAD generation.
- Separate CAD environment: .venv-cad
- Reference sleeve STEP export and reimport verified.
- Dimensions: OD 30 mm, ID 10 mm, length 20 mm.
- Volume: 12566.37061 mm3.
- Four CAD tests passed.
- Ansys import verification pending university access.
- Phase 5 documentation will be consolidated at Phase 5.6.
- Next: Phase 5.2 blade section geometry.

## Phase 5.2 - Blade cross-sections
- Implemented B4-55 and B4-70 section generation.
- Geometry source: Carlton, Marine Propellers and Propulsion, Table 6.5.
- Eight radial stations from 0.2R to 0.9R.
- Generated 16 valid STEP preview solids.
- Geometry inputs read from Phase 4.7 ranking.json.
- Sharp edges assumed provisionally.
- One suspect ordinate at 0.3R interpolated, see source code.
- Preview extrusion of 0.5 mm for inspection only.
- Eight CAD tests passed.
- Next: Phase 5.3 radial positioning and blade twist.

## Phase 5.3 - Blade twist and radial positioning
- Wrapped eight B4-55 and eight B4-70 sections onto their station cylinders.
- Used the UniTS B4 pitch distribution, 15 degrees aft rake and +Z forward.
- Pitch angles decrease from 61.37 degrees at 0.2R to 26.34 degrees at 0.9R.
- Both STEP files reopened with eight valid closed loops each. All 11 CAD tests passed.
- Phase 5.2 edge assumptions and the interpolated 0.3R ordinate carry forward.
- Ansys import pending. Next is Phase 5.4, lofting one blade per design.
Phase 5.3 now exports a framework and a shaded STEP preview together for B4-55 and B4-70. All 11 CAD tests passed.

## Phase 5.4 - Solid blade lofts
- Generated B4-55 and B4-70 blades from the Phase 5.3 section coordinates.
- Used the eight profiles from 0.2R to 0.9R, capped the root, and approximated the outer tip by tapering to a point at 1.0R.
- Default STEP volumes: B4-55 1497.08 mm3 and B4-70 1882.93 mm3. Each reopened as one valid solid with one closed shell.
- All 13 CAD tests passed. Ansys import pending.
- Next: Phase 5.5, fit the hub and pattern four blades around the shaft.

## Phase 5.5 and 5.6

- 5.5 completed: cylindrical hub and four-blade assembly for B4-55 and B4-70, exported as one valid closed solid each.
- 5.6 completed: STEP geometry audit, dimensioned views and consolidated Phase 5 documentation.
- Development verification: both propeller audits passed and all 19 CAD tests passed.
- Pending: Ansys import confirmation and verification of the provisional section ordinate at r/R = 0.3.
- Next: finish the remaining checks, then plan the versatility extensions.

## Phase 5.7 - Candidate CAD across all six optimizer families

- Added route-to-CAD export for the overall winner, runner-up, any feasible sampled rank, each family winner, or a directly specified feasible design.
- Verified the default route selects two B4-55 geometries and the harbor-heavy route exports a three-bladed B3-50 winner.
- Development verification passed for all six family-best STEP exports, 22 CAD tests and 39 numerical tests.
- Updated the collective Phase 5 document. Ansys import and the provisional section ordinate remain pending.

## Guided terminal interface

- Added a Windows launcher and an English menu for route entry, six-family selection, CAD generation, engineering studies and output browsing.
- Custom crossings can be saved and reopened. Numerical work uses .venv and CAD uses .venv-cad.
- Development verification: 42 tests passed. A custom harbor-heavy crossing selected B3-50 and produced an audited STEP.
- Phase 5 CAD implementation is complete through 5.7. Ansys import and the provisional blade-section ordinate remain open.

## Terminal interface refinement

- Simplified the main menu to seven options.
- Consolidated results navigation into Browse results.
- Finalized collective Phase 5 documentation covering 5.1 through 5.7.
- Phase 6 awaits Ansys access.

## Phase 4.9 — Engineering feasibility constraints

Status: Implemented

- Added optional engineering feasibility screening across all six propeller families.
- Added minimum RPM, torque and power reserve constraints.
- Added rotational tip speed and optional hull clearance limits.
- Added disc loading, expanded blade area loading and optional cavitation number calculations.
- Integrated the study into Explore calculations and studies.
- Preserved the original optimisation and CAD workflows.
- Delft 372 example with 5% motor reserve selects B4-55,
  D = 96.5 mm, P/D = 1.4, with a 0.6492% shaft energy penalty.
- Structural strength and cavitation inception remain unverified.
- Phase 4.8 remains deferred.
- Phases 6 and 7 remain pending ANSYS access.

