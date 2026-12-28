![Ferry Propeller Designer — Delft 372 model and B4-55 propeller](docs/assets/designer.png)

# Route-specific electric ferry propeller designer

**Which propeller uses the least shaft energy over a crossing, and how much motor headroom does it leave?**

This Python tool matches propellers to a model ferry's harbour and cruise loads. Choose a crossing, compare six Wageningen B-series families, then export the selected propeller as a STEP solid. The guided terminal handles route entry, calculations and CAD generation.

[Run the example](#run-the-example) · [Engineering study](docs/phase4_9_engineering.md) · [CAD guide](docs/phase5_cad.md) · [Technical documentation](docs/status.md)

> **Delft 372 result** · The lowest-energy sample uses **1.288747 Wh** across two shafts. Its cruise torque sits just **0.033%** below the motor limit. Reducing diameter by **4.1 mm** raises that margin above **5%** for **0.65%** more trip energy.

## Run the example

On Windows, install Python 3.11 with the Python launcher. Download or clone the repository, then double-click **Start-Ferry-Designer.cmd** in the project folder. You can also launch it from PowerShell there.

```powershell
.\Start-Ferry-Designer.cmd
```

The launcher offers to install numerical dependencies on first use. CAD has a separate environment, installed on request. The complete workflow runs without Ansys.

1. Press **Enter** for **Use the Delft example**.
2. Choose **1 · Find the best propeller**. Look for **B4-55**, **100.6 mm**, **P/D 1.4**.
3. Choose **3 · Explore calculations and studies → 6 · Engineering feasibility**. Enter **5** for reserve. Press **Enter** at each of the next three prompts to keep the remaining defaults.
4. Choose **2 · Generate CAD → 5 · Enter family, diameter and pitch**. Select **B4-55**, enter **96.5** and **1.4** to build the screened design. For the original optimum, choose **Winner only** instead.
5. Open **Browse results** to inspect the ranking, study report and CAD files.

Try **Change crossing → Create a crossing** to choose measured speeds, minutes per leg and motor limits. Type `back` to cancel a prompt or `quit` to leave. The [terminal guide](docs/terminal.md) covers every menu and output location.

## What the motor limit changes

The Delft 372 example uses a 2.47 m catamaran model, two direct-drive shafts and an illustrative three-minute crossing. Each motor is limited to 1,800 RPM, 0.150 N·m and 25 W. Both designs below use four blades and a pitch-to-diameter ratio of 1.4.

| Per crossing unless stated | Lowest shaft energy | Minimum 5% reserve |
|:---|---:|---:|
| Diameter | 100.6 mm | 96.5 mm |
| Harbour · 2.97 kn for 60 s | 0.109958 Wh | 0.109996 Wh |
| Cruise · 4.41 kn for 120 s | 1.178789 Wh | 1.187117 Wh |
| **Total for both shafts** | **1.288747 Wh** | **1.297113 Wh** |
| Cruise shaft speed | 1,126.0 RPM | 1,193.9 RPM |
| Cruise torque reserve | 0.0325% | 5.0480% |
| Cruise tip speed | 5.931 m/s | 6.032 m/s |

The smaller propeller spins faster to deliver the same thrust. Almost all the additional energy goes into the cruise leg. The 5% reserve is an example chosen for comparison. The study leaves the default ranking unchanged.

### Two different comparisons

- **Route versus cruise.** Within the B4-70 reference family, both objectives select the same refined design on this crossing. The resulting energy saving is **0%**. [Operating profile study](docs/phase4_6_route_study.md)
- **Family versus family.** Holding the route objective fixed, the best B4-55 sample uses **1.168% less** estimated shaft energy than the best B4-70. All six family winners reach the pitch search ceiling. [Full ranking](docs/phase4_7_series.md)

## How a crossing becomes a propeller

| Stage | What the program does |
|:---|:---|
| **01 · Hull** | Reads measured resistance at each selected speed. Applies wake and thrust deduction, then splits thrust between shafts. |
| **02 · Open water** | Evaluates thrust and torque coefficients for each diameter, pitch ratio and blade family. |
| **03 · Motor** | Solves for shaft speed at the required thrust on each leg. Rejects a design if either leg exceeds a motor limit. |
| **04 · Search** | Ranks feasible geometries by total shaft energy. The default run evaluates **40,842** samples across six families. **21,813** pass. |
| **05 · Geometry** | Wraps blade sections around the shaft, lofts a blade, joins the blade pattern to a hub and reopens the STEP file for measurement. |

![CAD renderings of the B3-50, B4-55 and B5-60 model propellers](docs/assets/families.png)

The renders show actual exported geometries. In **B4-55**, the first digit gives the blade count and 55 means the expanded blade area equals 55% of the swept disc area. The search covers **B3-50, B3-65, B4-55, B4-70, B5-60 and B5-75**.

<details>
<summary><strong>Inspect the dimensioned B4-55 export</strong></summary>

![Diameter, hub dimensions and section measurements for the B4-55 winner](docs/assets/b4-55.png)

The [CAD audit](docs/phase5_cad.md) checks the reopened solid, closed shell, hub, blade positions and sampled surface geometry. The STEP files use millimetres.

</details>

<details>
<summary><strong>Reproduce the reference run and tests in PowerShell</strong></summary>

From the project root, use the environments installed by the launcher and CAD menu. [Manual setup](docs/terminal.md) is also available.

```powershell
.\.venv\Scripts\python.exe -m src.series
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv-cad\Scripts\python.exe -m src.candidate_cad --rank 1
.\.venv-cad\Scripts\python.exe -m unittest discover -s cad_tests -v
```

The reference ranking is in `results/series/delft372_crossing/ranking.json`. Find each CAD run in `results/cad/candidates/delft372_crossing/`. Engineering reports stay local under `results/engineering/`.

</details>

## Scope and evidence

The numerical designer, engineering study and CAD export are complete. **Ansys Fluent comparison is deferred.** The current evidence covers calculation checks and exported geometry. Physical performance remains unverified.

The measured input is model-scale hull resistance. A series regression predicts propeller loads. Wake, thrust deduction and motor limits are assumptions. Model Reynolds numbers are low relative to the regression reference, so small predicted differences may be unresolved in practice. Reported Wh cover mechanical shaft work. Battery consumption, structural strength and cavitation inception remain outside the demonstrated scope.

[Project status and evidence](docs/status.md) · [Hull data and attribution](docs/phase1_pitch_and_hull.md) · [Coefficient verification](docs/phase2_route_verification.md) · [Sensitivity analysis](docs/phase4_4_sensitivity.md)
