# Phase 5 — Propeller CAD generation and verification

## Current result

The pipeline generates four-bladed B4-55 and B4-70 propeller STEP solids from the corresponding selected designs in the Phase 4.7 ranking. Each export contains one valid solid with one closed shell. The Phase 5.6 audit reopens the exports, checks their scale and hub, verifies four equally spaced tips, and compares sampled blade surfaces with the tabulated sections and pitch distribution. Dimensioned views and a machine-readable audit accompany the exports.

The current default case is `delft372_crossing`. B4-55 is the lower-energy series winner in this case. B4-70 provides the second series design for the CAD comparison. Each export represents that series' route-selected design. The separate cruise-baseline comparison remains in the numerical model.

This is the consolidated record for submodules 5.1–5.6. Ansys import of the assembled propellers and confirmation of one substituted source ordinate remain pending. The CAD audit establishes consistency with the implemented geometry data. The pending source review limits claims about exact reproduction of the published geometry.

## Environment and conventions

The Windows repository is `C:\Projects\ferry-propeller-designer`. Numerical work uses `.venv`, and CAD commands use `.venv-cad\Scripts\python.exe` directly. The tested CAD packages are CadQuery 2.6.1, cadquery-ocp 7.8.1.1.post1 and Rich 13.9.4, as pinned in `requirements-cad.txt`. The dimensioned views use NumPy and Matplotlib, which are available through the CAD dependency stack.

All CAD lengths are in millimetres. The numerical model uses SI units where stated in its inputs and results. The shaft lies on Z, with +Z forward. Positive theta runs from +X toward +Y. The leading edge leads in positive theta. Positive pitch gives positive axial advance per positive revolution. A 15-degree aft rake places the generator at `z = -r tan(15°)`.

## Submodules and files

| Submodule | Implementation | Output under `results/cad` |
|---|---|---|
| 5.1 STEP compatibility trial | `src/cad_check.py` | `check/reference_sleeve.step`, `check/check.json` |
| 5.2 Radial sections | `src/blade_sections.py`, `data/b4_sections.csv` | `sections/<case>/sections.step`, `sections.json` |
| 5.3 Pitch, wrapping and rake | `src/blade_twist.py`, `src/framework_preview.py` | `twist/<case>/framework.json`, framework and shaded STEP previews |
| 5.4 Blade loft and closure | `src/blade_loft.py` | `blades/<case>/<series>_blade.step`, `loft.json` |
| 5.5 Hub and blade pattern | `src/propeller_assembly.py` | `propellers/<case>/<series>_propeller.step`, `assembly.json` |
| 5.6 Export audit and dimensions | `src/cad_audit.py` | `audit/<case>/audit.json`, `section_checks.csv`, dimensioned PNG views |

### 5.1 — STEP trial

The reference sleeve has an outside diameter of 30 mm, a bore of 10 mm and a length of 20 mm. Its expected volume is `4000π mm³`. The generator exports and reopens the STEP, verifying diameters, length, bounding dimensions and volume. The stored trial report records Ansys import as pending.

### 5.2 — Radial sections

The section CSV contains stations from r/R = 0.2 to 0.9 in steps of 0.1. For four blades, chord is `c = chord_factor × D × area_ratio / 4`, and maximum section thickness is `t = (t/D) × D`. The generator position is the tabulated fraction of chord. Face and back ordinates are multiplied by maximum thickness.

The existing implementation cites Carlton, *Marine Propellers and Propulsion*, Table 6.5, printed pages 104–105. It records the thickness rule `t/D = A − 4B` and the conversion of the tabulated chord coordinate to x/c. The flat-section STEP is a display of sixteen thin solids, with eight stations for each series.

At r/R = 0.3 and the source coordinate P = +0.4, the implementation substitutes V2 = 0.8904 for the suspect value 0.8020, using the mean of 0.8875 and 0.8933. The corresponding CSV row has x/c = 0.21, face/t = 0.0148 and back/t = 0.9052. This substitution remains provisional and must be checked against a reliable copy of the original table before interpreting CFD differences.

### 5.3 — Pitch, wrapping and rake

Nominal pitch is `P = D × pitch_ratio`. The local section angle is `beta = atan(P_local / (2πr))`. The implemented pitch multipliers are recorded below.

| r/R | 0.2 | 0.3 | 0.4 | 0.5 | 0.6 | 0.7 | 0.8 | 0.9 |
|---|---|---|---|---|---|---|---|---|
| Local pitch / nominal pitch | 0.822 | 0.887 | 0.950 | 0.992 | 1.000 | 1.000 | 1.000 | 1.000 |

The code attributes these values to the B4 drawing in the University of Trieste open-water propeller lecture, PDF page 19. Let `a = generator − x` and let y be the section ordinate. The wrapping uses `arc = a cos(beta) − y sin(beta)` and `z = a sin(beta) + y cos(beta) − r tan(15°)`. With `theta = arc/r`, the Cartesian coordinates become `(r cos(theta), r sin(theta), z)`.

Each face/back pair forms a closed wire. The framework STEP retains the eight station wires. Shaded STEP files visualize the sampled stations as separate thin solids. They help inspect orientation before lofting.

### 5.4 — Blade loft

The loft passes through the eight section wires with a maximum surface degree of three. A vertex at `(R, 0, −R tan(15°))` closes the tip. A ruled face between the root face/back curves caps the curved root loop. The resulting blade must have one valid solid, positive volume and one closed shell. Export and reimport must preserve volume within relative tolerance 1e-5.

The span from 0.9R to the tip is determined by the loft to that point. Leading and trailing edges meet sharply. These are explicit geometry approximations for later meshing and CFD assessment.

### 5.5 — Hub and four-blade pattern

The blade is rotated through 0, 90, 180 and 270 degrees about Z. Each blade overlaps the cylindrical hub, and a Boolean union produces one solid. Hub diameter is 0.21D. The root station lies at r = 0.10D, so the chosen hub radius provides an overlap of 0.005D at the nominal root radius.

The hub extends 0.02D beyond each axial bound of the curved root. Its length therefore changes with the root geometry. It has flat ends and sharp blade junctions. The diameter and axial margins are modelling assumptions introduced in 5.5. The assembly report retains the selected design, hub dimensions, overlap volumes and STEP volume.

### 5.6 — Audit of the exported solids

The audit reads the selected design from `ranking.json`, its corresponding `framework.json`, the assembly record and the final STEP. It requires the diameter and pitch ratio to agree across those inputs.

For each reopened STEP, the audit checks a valid solid with one closed shell, positive volume, diameter along X and Y, centring on the shaft axis, volume consistency, four tip vertices at the expected angles and raked axial position, and the cylindrical hub radius and axial bounds.

At r/R = 0.3, 0.5, 0.7 and 0.9, it samples five points from each face/back curve for all four blades. This gives 160 surface-distance measurements per design. A nearest-point calculation on the exported skin recovers actual surface coordinates. Unwrapping these points checks radial position, chord coordinates, ordinates and rake. The leading/trailing face points recover chord and local pitch, accounting for unequal endpoint ordinates at the inner stations. Positive recovered pitch checks the implemented handedness convention.

The coordinate tolerance is 0.00002D, approximately 0.002 mm for the current designs. Recovered chord tolerance is twice this value, and recovered pitch tolerance is ten times this value. These numerical tolerances check CAD consistency. They do not quantify the uncertainty of the source tables or the hydrodynamic model. Surface sampling covers the listed stations and points. The CAD kernel additionally checks overall shape validity.

The audit stores SHA-256 hashes of the ranking, framework, assembly record, section CSV and both STEP files. It reports a failed status when a run raises an error. The dimensioned views and CSV are refreshed after both designs pass. Read the audit status and hashes when associating a drawing with an export.

## Default-case measurements

| Quantity | B4-55 | B4-70 |
|---|---|---|
| Diameter, mm | 100.600 | 100.200 |
| Nominal P/D | 1.400 | 1.400 |
| Pitch at 0.7R, mm | 140.840 | 140.280 |
| Expanded chord at 0.7R, mm | 29.65688 | 37.59504 |
| Hub diameter, mm | 21.126 | 21.042 |
| Hub length, mm | 24.33150 | 29.71596 |
| Solid volume, mm³ | 14390.72847 | 17705.78180 |
| Joined solid / closed shell | 1 / 1 | 1 / 1 |
| Verified tip positions | 4 | 4 |

Both selected pitch ratios are at the numerical search boundary. The CAD generation preserves those selections. The current numerical ranking and its operating-point constraints remain the source of the design selection.

## Reproduction in PowerShell

For the incremental 5.6 package, run from the existing Windows repository.

```powershell
Set-Location C:\Projects\ferry-propeller-designer
Expand-Archive "$env:USERPROFILE\Downloads\Phase5_6_CAD_Audit.zip" -DestinationPath . -Force
.\.venv-cad\Scripts\python.exe -m src.cad_audit
.\.venv-cad\Scripts\python.exe -m unittest discover -s cad_tests -v
explorer .\results\cad\audit\delft372_crossing
```

For a full CAD rebuild from the existing Phase 4.7 ranking, use the following commands in order.

```powershell
Set-Location C:\Projects\ferry-propeller-designer
.\.venv-cad\Scripts\python.exe -m src.cad_check
.\.venv-cad\Scripts\python.exe -m src.blade_sections
.\.venv-cad\Scripts\python.exe -m src.blade_twist
.\.venv-cad\Scripts\python.exe -m src.blade_loft
.\.venv-cad\Scripts\python.exe -m src.propeller_assembly
.\.venv-cad\Scripts\python.exe -m src.cad_audit
.\.venv-cad\Scripts\python.exe -m unittest discover -s cad_tests -v
```

For another generated ranking, pass `--ranking` to the section and twist commands and use the resulting `--framework` path for loft and assembly. The audit derives the case folder from its ranking path. Explicit `--framework` and `--assembly-dir` arguments support an existing custom layout. An example audit of an already generated case follows.

```powershell
.\.venv-cad\Scripts\python.exe -m src.cad_audit --ranking results/series/harbor_study/ranking.json
```

The normal CAD test suite contains 19 tests after this update. New checks cover STEP surface measurement, mirrored handedness, scale errors, stale design inputs and replacement of a prior passed status after a failed run. Existing tests cover the sleeve, sections, twist, loft and assembly scaling. The 19 tests passed in the development environment. Run the same command locally to verify the Windows installation.

After the audit and tests succeed, apply the status update in the agreed delivery workflow below, then commit the implementation and documentation.

```powershell
git add -- src/cad_audit.py cad_tests/test_cad_audit.py docs/phase5_cad.md docs/status.md
git diff --cached --stat
git commit -m "Complete Phase 5.6 CAD audit and consolidate Phase 5 documentation"
git push
git status
```

## Agreed delivery workflow

Every submodule delivery includes the complete PowerShell extraction and execution commands, verification, an update to docs/status.md, and commit/push commands. CAD uses the direct .venv-cad executable. One collective technical document is written at the end of each main phase. Status is updated at every submodule.

The current docs/status.md remains in the Windows repository. Append the following update once to retain its earlier entries.

```powershell
Set-Location C:\Projects\ferry-propeller-designer

@'

## Phase 5.5 and 5.6 status update - 2026-12-11

- 5.5 implementation complete. B4-55 and B4-70 each export as one valid, closed solid with a cylindrical hub and four blades.
- 5.6 implementation complete. STEP audit, section checks, dimensioned views and the collective document docs/phase5_cad.md are delivered.
- Last verified development check was 19 CAD tests passing and both default-case STEP audits passing. Windows verification follows the local run output.
- Hub diameter is 0.21D with sharp blade junctions, recorded as a modelling assumption.
- Pending Phase 5 exit checks are Ansys import confirmation and verification of the provisional r/R = 0.3 section ordinate.
- Next action is to resolve those exit checks, then agree the additional phases for versatility.
- Delivery workflow for every submodule includes the full PowerShell commands, verification, docs/status.md update, commit and push. Use .venv-cad/Scripts/python.exe directly for CAD. Keep one collective technical document per main phase.
'@ | Add-Content -Path .\docs\status.md -Encoding UTF8

$phase5Commit = git rev-parse --short HEAD
Add-Content -Path .\docs\status.md -Value "- Checkout before this status update $phase5Commit" -Encoding UTF8
```

## Remaining checks for the Phase 5 exit

| Item | Current evidence | Remaining action |
|---|---|---|
| STEP geometry and dimensions | Both default-case exports passed the audit | Reproduce on the Windows CAD environment |
| Ansys import | No assembled-propeller import confirmation is recorded | Open each assembled STEP, confirm one solid body and the millimetre scale |
| Source ordinate | Existing substitution documented above | Verify the r/R = 0.3 value against the source table and regenerate if it changes |
| CFD suitability | Hub, root, tip and edge approximations recorded | Assess them during geometry preparation and meshing |

For the Ansys check, the measured tip-to-tip diameters should be 100.6 mm and 100.2 mm, equivalent to 0.1006 m and 0.1002 m. Inspect the blade roots and tips after import. Record the Ansys version, observed units, body count and measurements in this document when the check has been performed. The automated audit currently leaves `ansys_import` as `pending`.

## Geometry references retained from the implementation

The section source and local transcription rules are recorded in `src/blade_sections.py`. The remote Carlton PDF could not be reopened during the 5.6 review, so its provisional ordinate remains unresolved. [Carlton, Marine Propellers and Propulsion, Table 6.5](https://cembercikutuphanesi.biz.tr/propeller/Marine%20Propellers%20and%20propulsion%20%28CARLTON%29%20.pdf#page=127)

The pitch distribution is attributed in `src/blade_twist.py` to the B4 drawing on PDF page 19 of the University of Trieste lecture. [Elica Isolata, Paolo Frandoli](https://moodle2.units.it/pluginfile.php/502431/mod_resource/content/0/cap_06%20Elica%20isolata.pdf#page=19)

## 5.7 — Export any feasible candidate from the six-family search

Use `src.candidate_cad` as the CAD entry point for new cases. It reads the route case, runs the existing Phase 4.7 search across B3-50, B3-65, B4-55, B4-70, B5-60 and B5-75, and retains feasible individuals across the sampled diameter and pitch combinations. The original Phase 5.1–5.6 commands above reproduce the historical B4 comparison.

With no selection flags it exports the two lowest-energy sampled designs, or one when only one feasible candidate exists. Rank counts individual geometries, so both can belong to the same family. Ties use blade count, area ratio, diameter and pitch as secondary ordering keys. A no-feasible result ends with an explanatory message. An explicit design inside the case diameter envelope and P/D interval 0.6–1.4 is evaluated directly on every leg, even if it fell between the search samples.

From the project root, run one of these commands depending on which exports you want.

~~~powershell
.\.venv-cad\Scripts\python.exe -m src.candidate_cad
.\.venv-cad\Scripts\python.exe -m src.candidate_cad --rank 3
.\.venv-cad\Scripts\python.exe -m src.candidate_cad --family-bests
.\.venv-cad\Scripts\python.exe -m src.candidate_cad --design B5-60 98.9 1.4
.\.venv-cad\Scripts\python.exe -m src.candidate_cad --case examples/harbor_study.json --rank 1
~~~

Each successful run publishes a fresh folder inside `results/cad/candidates/<case>`. Its selection record contains the input operating conditions, family, diameter, pitch, energy and leg results. Each design has flat section coordinates, twisted station coordinates and wires, a single-blade STEP, a full propeller STEP, dimensions and the reopened STEP audit. This command generates from the case directly and works without a previously exported ranking or companion family.

**Geometry.** The generator uses the three-bladed outline, generator location and maximum-thickness location for B3. B4 and B5 use the shared four-to-seven-blade outline. At each station thickness follows t/D = Aᵣ − ZBᵣ. B3 and B5 have constant face pitch. B4 retains its reduced root pitch. The Z blades are spaced at 360°/Z. For odd Z the measured diameter is twice the tip radius about the shaft. Bounding-box spans can be smaller than the swept diameter. The audit checks each expected tip and samples ten surface points for each of four stations on each blade. Geometry source: Carlton, Table 6.5, [Geometry of the Wageningen B-Screw Series](https://www.sciencedirect.com/topics/engineering/propeller-series).

The assumed cylindrical hub, root junction, sharp edges, point tip and provisional section ordinate in the earlier Phase 5 record still apply. CAD coverage applies to the six families offered by this optimizer. The planned Fluent comparison can use the existing selected propellers.
