# Project status and documentation

**28 December 2026 · Numerical design and CAD complete · Ansys Fluent comparison deferred**

The designer takes a two-leg Delft 372 crossing through thrust matching, motor screening, energy ranking and STEP export. The [README](../README.md) gives a reproducible demonstration. The [terminal guide](terminal.md) covers setup and the guided menus.

## Scope by phase

| Phase | State | Evidence and documentation |
|:---|:---|:---|
| 0 · Workspace | Complete | Windows launcher, separate Python environments and test suites |
| 1 · Reference case | Complete | [Hull data](phase1_pitch_and_hull.md) · [Propulsion assumptions](phase1_propulsion.md) · [Trial calculation](phase1_trial_propeller.md) · [Motor and crossing](phase1_motor_and_crossing.md) |
| 2 · Open water | Complete | [B4-70 calculator](phase2_open_water.md) · [Reference points](phase2_route_verification.md) |
| 3 · Operating points | Complete | [Thrust matching and continuous motor limits](phase3_matching.md) |
| 4.1–4.3 · Optimisation | Complete | [Feasibility](phase4_1_feasibility.md) · [Objectives](phase4_2_objectives.md) · [Grid refinement](phase4_3_refinement.md) |
| 4.4–4.6 · Robustness | Complete | [Sensitivity](phase4_4_sensitivity.md) · [B4-70 designer](phase4_5_mvp.md) · [Route profiles](phase4_6_route_study.md) |
| 4.7 · Six families | Complete | [Expanded search and ranking](phase4_7_series.md) |
| 4.8 · Electrical energy | Outside release scope | No measured efficiency map, inverter model or hotel loads. All energy results are at the shafts. |
| 4.9 · Engineering feasibility | Complete | [Optional limits, loading and pressure inputs](phase4_9_engineering.md) |
| 5.1–5.7 · CAD | Complete | [Sections, twist, loft, hub, STEP audit and candidate export](phase5_cad.md) |
| 6 · Ansys Fluent | Deferred | Geometry import, mesh checks and matched-thrust comparison await access. |
| 7 · Demonstration and handoff | Documented for the current scope | Setup, demonstration, reference results and test commands are available. A CFD appendix depends on Phase 6. |

## Which result should I quote?

| Question | Reference result |
|:---|:---|
| What does the 100 mm, P/D 1.0 B4-70 trial consume? | 1.40337 Wh using the current torque coefficient. The initial hand estimate was 1.4053 Wh. |
| Does route weighting beat cruise selection here? | Both refined B4-70 objectives choose 100.2 mm at P/D 1.4 and 1.303976 Wh. Savings are zero. |
| Which family wins the default search? | B4-55 at 100.6 mm and P/D 1.4, 1.288747 Wh. The second family is B3-50. |
| What happens with 5% unused motor capacity? | B4-55 at 96.5 mm and P/D 1.4, 1.297113 Wh. The study is separate from the default ranking. |
| Which CAD files should be compared? | B4-55 and B4-70 are the selected family comparison. The two lowest-energy individual designs can both be B4-55. |

## Verification record

The documentation review reproduced the default and 5% reserve searches. **47 numerical tests and 22 CAD tests passed** in the Linux development environment. The [test commands](../README.md) let a Windows user repeat them. A clean Windows clone and release tag have not been verified here.

The geometry audit measures consistency with the implemented sections. One provisional ordinate at r/R = 0.3 needs source confirmation. The hub, root, edges and tip are simplified. These limits matter when interpreting small performance differences.

## Deferred comparison

Reopen the 100.6 mm B4-55 and 100.2 mm B4-70 STEP files in Ansys. Verify scale, one body and blade orientation. Check the reference operating point, integrated thrust and torque, mesh sensitivity and convergence. Compare the two designs at matched required thrust for both legs. Report an unresolved ranking if uncertainty spans the predicted difference. No CFD results are claimed.

[Return to the README](../README.md)
