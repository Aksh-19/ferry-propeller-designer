# Phase 4.3 | Refinement and motor limits

Run from the repository root with Python 3.11 after Phase 4.2.

    python -m pip install -r requirements-refine.txt
    python -m src.refine
    python -m unittest discover -s tests -v

The command generates results/refinement/energy.png, designs.csv and convergence.csv.
Use --case PATH and --out DIRECTORY for separate runs. The map uses the final
uniform grid on the left and all near-best samples on the right. Lines show
individual motor limits and can extend into areas excluded by other checks.

## Inputs and decision

Reuse src.match_route.DEFAULT_CASE, its two-leg resistance and motor inputs,
the existing B4-70 open-water model and the Phase 4.2 ranking. No new measured
data. Re-solve RPM for required thrust on each leg. Sum shaft power times time
for both shafts in Wh. Battery losses are excluded. The default search spans
80 to 120 mm and P/D 0.6 to 1.4. Keep every previous sample and refine around
both objective winners. Local steps are 0.25 then 0.05 mm and 0.005 then 0.001
in P/D. The 1% energy allowance is an exploratory comparison choice.

| Grid | Cumulative passes / tested | Best mm | P/D | Wh |
|---|---:|---:|---:|---:|
| 5 squared | 10 / 25 | 100 | 1.4 | 1.304359 |
| 21 squared | 217 / 441 | 100 | 1.4 | 1.304359 |
| 41 squared | 851 / 1681 | 100 | 1.4 | 1.304359 |
| 81 squared | 3370 / 6561 | 100 | 1.4 | 1.304359 |
| Local 1 | 3393 / 6591 | 100 | 1.4 | 1.304359 |
| Local 2 | 3587 / 6807 | 100.2 | 1.4 | 1.303976 |

Both objectives still agree. Zero savings against cruise-only selection.
The 0.029% improvement over the coarse grid leaves 0.0565% torque reserve.
At P/D 1.4, 100.25 mm fails cruise torque. Of 307 samples within 1% of
minimum energy, 94.5 mm at 1.4 has the most minimum torque reserve across
legs (6.91%, 1.316652 Wh). Sampling density varies. Counts are not probabilities.

## Verification and handoff

23 unittest checks passed in the development environment including four
refinement tests. Default Rich report, CSVs and PNG generated successfully.
The energy estimate changed little, but pitch remains at the search ceiling.
The sampled minimum is not proof of a continuous optimum. Model-scale Reynolds
effects, resistance, wake, thrust deduction and assumed motor limits remain
uncertain. Phase 4.4 should hold each candidate fixed, perturb these inputs
one at a time and re-match RPM to compare failures and energy. Start with
cruise resistance for 100.2 and 94.5 mm. No hardware selection yet.
