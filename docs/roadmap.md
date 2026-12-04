# Route-specific propeller designer for an electric ferry
## Project roadmap and handoff for a new Windows chat

**Starting state:** Project selected. Implementation has **not started**. The user has a Windows laptop and university access to Ansys. The repository, datasets, vessel scale, motor, design limits and software versions still need to be established. Time is flexible. Work is laptop-only, with no hardware required.

**Product:** Give the tool a reference hull, motor limits, and a crossing with a harbor leg and a cruise leg. It should return one feasible fixed-pitch propeller, an RPM schedule for that propeller, estimated shaft energy per crossing, and a comparison with a cruise-optimized design. The finished project also generates propeller CAD and checks selected predictions in Ansys Fluent.

**Why build it:** A designer choosing a propeller for peak cruise efficiency might choose differently when the vessel spends much of its trip at reduced speed. Our contribution is the working design tool, the geometry it produces, and evidence about when route-aware selection makes a meaningful difference. Existing experiments supply inputs and benchmarks. A tie between designs is a legitimate result.

## 1. What counts as done?

| Release | Deliverable | Demonstration |
|---|---|---|
| First verified calculator | Open-water thrust, torque and shaft power for a specified B-series propeller and operating point | Reproduce published coefficient curves and an independently worked numerical case. |
| **Working MVP** | Runnable Windows tool with one example hull, motor definition, two-leg crossing, constrained propeller search and cruise baseline | Change a leg duration and rerun. Show the recommendation, RPM and torque margins on both legs, and energy difference. Demonstrate an infeasible input as well. The recommendation may stay the same. |
| **Portfolio release** | MVP plus parameterized CAD, Fluent comparisons, uncertainty assessment, technical report and reproducible GitHub release | Start from the example configuration, reproduce the selected design, open its STEP file, and trace the claims in the report to model results and saved CFD evidence. |

The MVP ends at Phase 4. A CLI that reads a human-editable case file and writes a summary, CSV and plots is sufficient. A graphical interface, battery model, variable-pitch propeller, new blade-section family, whole-ship CFD, cavitation, structural sizing and fabrication are possible future projects. Keep the v1 claim at **preliminary hydrodynamic selection**. Shipboard performance and manufacturing readiness require additional evidence.

## 2. Design brief for version 1

| Item | Agreed scope or decision needed |
|---|---|
| Hull and water | One reference hull in calm, deep water at one loading condition. Delft 372 is the preferred benchmark. Record the tested hull spacing and scale. Select two speeds supported by the resistance curve. Harbor is the name of a low-speed leg; shallow-water effects are outside this model. |
| Vessel arrangement | One motor *type*. Choose and document the number of identical shafts, how thrust is shared, and direct drive or an explicit gear ratio. A symmetric twin-shaft reference is a reasonable first choice for a catamaran. |
| Route | Two steady forward legs with through-water speed and duration. Show implied distances. Both designs complete exactly the same itinerary within each comparison. Acceleration, berthing and hotel loads are outside the shaft-energy estimate. |
| Propeller family | Four-bladed fixed-pitch Wageningen B-series with one supported expanded blade-area ratio. Select **diameter and pitch-to-diameter ratio** inside the documented family limits and a physical diameter envelope. Each candidate keeps one geometry for the entire crossing. |
| Required inputs | Resistance versus speed, water density and scale, propeller-series data, admissible diameters/pitches, hull interaction assumptions, motor RPM/torque/power envelope, shaft count, leg speeds and durations. Record units and provenance for each. |
| Required outputs | Propeller parameters, per-leg required and achieved thrust, RPM, torque, power, constraint margins, leg and total shaft kWh, baseline comparison, rejected-candidate reasons and sensitivity summary. Report per-shaft values separately from vessel totals. |
| Decision rule | Minimize total shaft energy amongst candidates feasible on **every** leg. Rank candidates over a stated search resolution. Report near-ties if the ranking depends on plausible input variation or numerical resolution. |
| Motor and battery | A documented illustrative motor envelope is acceptable until a suitable public continuous-duty curve is available. Make that status visible in the demo. Battery kWh is a separate output only if motor/drivetrain efficiency is modeled. |
| Software | Python, Git/GitHub, a parametric CAD tool capable of STEP export, and university-licensed Ansys Fluent. Pick the CAD backend after a Windows export/import trial. Project source and numerical examples should run independently of CAD and Ansys. |

## 3. Phase-by-phase build plan

### Phase 0 — Create the Windows workspace and GitHub repository

1. Create a short local project path, e.g. `C:\Projects\ferry-propeller-designer`. Check Git, Python and the installed Ansys/Fluent release. Record RAM, available disk, processor and the license actually accessible. Use those facts when choosing a CFD mesh budget.
2. Initialize one Git repository on `main`, create a GitHub remote under the user's account, set visibility according to the user's preference, and push the first commit. Starting with an empty remote or cloning a preinitialized remote both work. Pick one path to avoid divergent initial histories.
3. Create a local Python virtual environment, choose a supported Python version compatible with the numerical stack, and record a reproducible environment. Keep CAD in a separate environment if its dependencies conflict. Confirm a minimal Python check runs from PowerShell.
4. Add a README with the product brief and setup entry point, this roadmap under `docs/`, a small `docs/status.md`, and a `.gitignore` covering environments, caches, credentials and large solver outputs. Choose an appropriate license for original code before a public release. Record third-party data terms separately.
5. Use issues or a checklist for the phases. Keep status lightweight: last passing check, open decision, next action, and commit. Add project directories as their contents appear.

**Suggested repository map**

| Location | Purpose |
|---|---|
| `src/`, `tests/` | Numerical model, search, command-line entry point, and a few regression checks tied to engineering errors |
| `data/`, `examples/` | Source manifest, permitted processed tables or acquisition instructions, and runnable route/motor cases |
| `cad/`, `cfd/` | Geometry-generation inputs, compact CFD setup records, monitor exports and reproduction instructions |
| `docs/`, `results/` | Roadmap, decisions, final report and selected lightweight outputs. Keep bulky solver scratch local. |

**Exit check:** A fresh clone can recreate the numerical environment and run the initial check. The GitHub README identifies the first milestone. No university credentials or licensed solver binaries appear in Git.

### Phase 1 — Assemble one internally consistent reference case

- Locate the B-series performance coefficients, at least one independently published reference curve, and the geometry tables for the selected blade family. Record table and figure numbers, coefficient conventions, Reynolds number basis and valid input ranges.
- Obtain numerical resistance data for one Delft 372 configuration. Prefer measured values. If digitizing a plot, retain the source figure, calibration method and an estimate of reading error. Keep experimental and simulated columns distinct.
- **Resolve scale before choosing a motor.** Choose either a model-scale demonstrator with matching dimensions, speeds and motor, or a clearly labeled hypothetical full-scale ferry with a documented resistance extrapolation. For a full-scale estimate, address frictional scaling and the applicability of the propeller coefficients. Multiplying measured force by a single geometric scale factor is inadequate. A model-scale demo can unblock development while a full-scale case is being established.
- Define wake fraction, thrust deduction and the relationship between open-water and behind-hull torque. A first estimate may assume relative rotative efficiency of one. State which values are measured, sourced estimates, or design assumptions. Establish plausible sensitivity ranges and record their basis.
- Choose a physical maximum diameter, continuous motor envelope, shaft count, two speeds and durations. Trace diameter to installation geometry or label it as a design constraint. Check that both speeds lie within the usable resistance data. If Delft data cannot support the case, substitute one documented hull rather than blending unrelated curves.
- In the data manifest record source URL, author, table/page, units, scale, transformation, rights or redistribution status, and local filename. Supply extraction instructions for material unsuitable for redistribution.

**Deliverables:** A source manifest, hull table, coefficient set, assumptions sheet, and a small example case.  
**Exit check:** Trace both target speeds from original resistance data to expected total thrust and approximate power by hand. The units, vessel/model scale and per-shaft convention agree.

### Phase 2 — Build and verify the open-water calculator

Calculate advance coefficient, thrust coefficient, torque coefficient, thrust, torque, shaft power and open-water efficiency for a given geometry, RPM and inflow. The future implementation can choose its own functions and libraries.

**Verification:** Compare thrust and torque coefficients separately with published curves across several advance coefficients, including the operating region of interest. Use independent reference values rather than generating expected results with the same implementation. Check RPM versus revolutions per second, diameter versus radius, and charts displaying ten times the torque coefficient. Record discrepancies and the precision obtainable from the source before selecting tolerances.

**Deliverables:** One reference curve overlay, one numerical example and regression checks.  
**Exit check:** Both coefficients and dimensional outputs pass the recorded checks. Unsupported inputs return an intelligible reason.

### Phase 3 — Match a propeller to the hull, motor and route

For one candidate, walk through each leg from ship speed to resistance, required thrust per shaft, propeller inflow, required shaft speed, torque and energy. Solve for a shaft speed that meets thrust demand inside the valid forward-operating range. Check torque at that actual RPM, along with speed and power limits. Keep a record of each failed constraint.

**Bookkeeping checks for the new chat.** With equal thrust sharing, a consistent first model uses advance speed `V_A = V(1 − w)` and required thrust per propeller `T_req = R/[N(1 − t)]`. Here `R` is total vessel resistance, `N` is shaft count, `w` is wake fraction and `t` is thrust deduction. Shaft power per propeller is `2π n Q` for `n` in revolutions per second and shaft torque `Q` in N·m. With power in kW and time in hours, vessel shaft energy is the sum of `N × power per shaft × leg hours`. Document any gearing or torque correction at the point where it enters.

**Deliverables:** Per-leg operating-point table for one design, a hand check for one leg, and a deliberately infeasible motor example.  
**Exit check:** No infeasible operating point contributes an energy score. Doubling a leg duration with geometry and operating point held fixed doubles that leg's energy.

### Phase 4 — Deliver the route designer MVP

- Search the allowed diameter and pitch range. A transparent coarse grid with local refinement is a suitable first approach. Plot the feasible region and flag an optimum at a search boundary.
- Define the reference fairly: select the cruise-minimum-shaft-power design from the **same candidate set feasible on both legs**, then operate it over the identical crossing. Optimize the route-aware design over those same candidates using total energy. Under those conditions its computed objective can tie or improve on the reference; any worsening indicates an implementation or resolution inconsistency.
- Run a harbor-heavy and a cruise-heavy scenario. Keep the candidate set fixed to isolate the effect of route weighting. If a comparison is described as the same physical route, retain leg distances and recompute durations when changing speeds.
- Vary the major uncertain assumptions, especially hull interaction, resistance and motor limits. Show changes in feasibility as well as ranking. Display an honest “no feasible design” outcome and identify a binding constraint.
- Package one repeatable Windows run, readable input file, machine-readable results and a plot of energy versus design. Document what the user can safely change and what the data support.

**Exit check / MVP demo:** A fresh clone can reproduce the reference case without Ansys. A reviewer can edit a route, rerun the tool, see both designs and energy totals, inspect their constraint margins, and trace the result to the inputs. Tag this milestone before starting CAD or CFD.

### Phase 5 — Generate CAD from the selected design

Confirm the chosen CAD backend can export a simple STEP solid that imports into the installed Ansys version. Then reconstruct radial sections from the published four-blade-family geometry, apply the pitch distribution and blade orientation, loft the blade, form the hub and pattern the blades. Resolve root, tip and edge closures explicitly. Keep the design ID and inputs attached to each export.

**Deliverables:** Parameterized geometry generator or documented CAD template, baseline and finalist STEP solids, and one dimensioned view. If both designs coincide, use a clearly labeled feasible alternative to demonstrate the pipeline.  
**Exit check:** Reopen each STEP and check scale, handedness, diameter, pitch and chord at representative radial stations, blade count and watertightness. Record hub and edge approximations that could affect CFD. The exported dimensions match the optimizer output.

### Phase 6 — Check comparative performance in Ansys Fluent

Start with one baseline in open water and uniform inflow. A steady rotating-frame model and a one-blade periodic sector are sensible starting choices for identical evenly spaced blades. Confirm periodicity, frame definitions and force/torque integration, including sector-to-full-propeller scaling. Record domain extent, boundaries, fluid properties, turbulence and wall treatment, mesh and near-wall resolution, reference axis and sign conventions. Check both residual histories and stability of integrated thrust and torque.

1. Use one baseline point to estimate runtime and mesh sensitivity on the actual laptop. Compare calculated coefficients with the series reference at matched advance coefficient and a documented Reynolds basis. A comparison with a series regression carries a different evidential weight from an exact-geometry experimental test.
2. Compare the reference and finalist at representative harbor and cruise conditions. Start with the tool's RPM and inflow to check both thrust and torque. If CFD thrust differs materially from the requirement, obtain nearby operating points and interpolate or adjust RPM to **matched required thrust** before comparing shaft power.
3. Refine the mesh where it matters. Use multiple resolutions on the baseline and closest comparison, and check domain sensitivity as needed. Report uncertainty in the difference between candidates. If the ranking changes or falls within numerical uncertainty, report it as unresolved.
4. Archive compact setup instructions, mesh statistics, monitor histories, integrated results and selected images. Keep bulky case/data files outside ordinary Git history and provide their location or reproduction instructions.

**Exit check:** A reviewer can match each CFD point to the design ID, inflow, RPM and numerical-model prediction. The report distinguishes open-water CFD evidence from assumed hull interaction and projected voyage energy. If a high-resolution run exceeds the laptop budget, document the achieved resolution and narrow the claim.

### Phase 7 — Release, demonstrate and hand off

- Put the question, one example result, Windows setup, exact run command and expected outputs at the top of the README. Explain how to regenerate the example without a Fluent installation and how to reproduce CFD separately.
- Package a known-good route case, baseline case, selected CAD, results table, sensitivity plot, mesh study and a concise technical report. Report per-leg and total energy, relative difference and uncertainty. Include an example where the motor constraint changes the answer or makes a case infeasible.
- In the report distinguish digitized measurements, empirical correlations, assumptions, calculated estimates and CFD checks. Report actual results, including ties. Reserve claims about shipboard electricity savings for a model or measurements that cover that quantity.
- Test the release from a clean Windows clone. Tag a version, provide small downloadable artifacts where appropriate, and record dependency versions and the commit used for the final figures.

**Final demo:** Load route → select feasible design → inspect RPM and energy → change route → compare with cruise baseline → open CAD → show whether Fluent supports the ranking. An examiner should be able to choose a different route and understand the answer without opening the source code.

## 4. Decisions to resolve during implementation

| If this happens | How to proceed |
|---|---|
| Coefficient transcription or data extraction is ambiguous | Check original tables visually against a second source, starting with a single published operating point. Preserve uncertainty on digitized values. |
| A motor curve or full-scale resistance estimate is missing | Use a labeled illustrative motor or a consistent model-scale case, and state the limited interpretation. Keep the input replaceable. |
| All candidates fail or the largest diameter always wins | Inspect constraint margins, domain limits, units and search resolution. Enlarge a design bound only with a physical justification. A boundary optimum can be valid. |
| Changing the route never changes the selected design | Plot the leading candidates' leg-by-leg powers and inspect the crossover, if any. Report the range over which one design stays preferable. |
| CAD and performance tables represent different geometries | Resolve the discrepancy before interpreting CFD. Separate generic workflow tests from evidence for the actual candidate. |
| CFD and empirical rankings disagree | Check operating-point matching, geometry, scale, mesh and model assumptions. Retain both predictions in the report and explain what further evidence could resolve the decision. |

**Planning allowance:** The earlier estimate was roughly 100–140 hands-on hours for a scoped portfolio build. Treat it as a planning range. CAD reconstruction and reliable CFD comparisons carry the greatest schedule uncertainty. The working MVP can be delivered independently.

## 5. Starter sources and what to extract

| Source | Use in the project |
|---|---|
| [Oosterveld and van Oossanen, Further Computer-Analyzed Data of the Wageningen B-Screw Series](https://citeseerx.ist.psu.edu/document?doi=33effe719f9292950e7f89f1122695256f16a3fe&repid=rep1&type=pdf) | Original series description, dimensions, coefficient regressions and Reynolds treatment. Inspect table headings and signs in the scanned page. |
| [Bernitsas, Ray and Kinley, University of Michigan Report 237](https://trid.trb.org/View/393770) | Bibliographic record for the coefficient curves and applicability ranges. Obtain the report figures for verification. These curves are based on the same series as the regressions. |
| [B-series geometry appendix, section B.6](https://www.diva-portal.org/smash/get/diva2%3A1871601/FULLTEXT01.pdf#page=124) | Secondary cross-check for interpreting blade-section ordinates and radial dimensions during CAD reconstruction. |
| [CNR, Calm Water and Seakeeping Investigation for a Fast Catamaran](https://iris.cnr.it/handle/20.500.14243/173703) | Delft 372 test configurations and resistance measurements. Select one hull spacing and loading condition. |
| [NepTech, Delft 372 calm-water comparison, Figure 5](https://neptech.co/wp-content/uploads/2025/06/CFD_Report-DELFT_372-Calm-Water-EN.pdf#page=11) | Practical starting point to locate measured resistance versus speed. Use the EFD column for experimental data and trace its cited origin. |
| [ITTC, 1978 Performance Prediction Method](https://www.ittc.info/media/11796/75-02-03-014.pdf) | Reference for model-to-ship scaling and hull–propeller interaction. Document the subset of the method used and any simplifying assumptions. |

## 6. First message to use in the new chat

> I am starting the route-specific electric ferry propeller designer on my Windows laptop. I have university access to Ansys. Use this roadmap as our shared context. Start at Phase 0 with GitHub and a reproducible local environment. Help me build and understand one phase at a time. For our first session, walk me through the repo setup in PowerShell, check what is installed, and finish with a verified first commit and the next concrete task. Keep the numerical MVP ahead of CAD and Fluent. As we proceed, record actual decisions, data sources, test results and remaining uncertainties in the repo so another chat can resume from the latest commit.
