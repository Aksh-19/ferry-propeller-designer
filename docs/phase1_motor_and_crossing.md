# Phase 1 | Illustrative motor and crossing

Use `examples/delft372_crossing.json` together with the propulsion case it references. All three continuous motor constraints apply simultaneously to each direct-drive shaft: RPM <= 1800, Q <= 0.150 N m, and 2 × π × (RPM/60) × Q <= 25 W. They are rounded design assumptions chosen to leave headroom over the trial cruise loads. No commercial motor or measured duty rating is implied. Above about 1592 RPM the power cap reduces the allowed torque below 0.150 N m.

The illustrative steady-speed itinerary lasts 60 s in harbor and 120 s in cruise. There are two identical shafts. The following checks use rounded values from `docs/phase1_trial_propeller.md` and speeds in `data/delft372_series5a_resistance.csv`.

| Leg | Distance (m) | RPM headroom | Torque headroom (N m) | Power headroom (W) | Both-shaft energy (Wh) |
|---|---:|---:|---:|---:|---:|
| harbor | 91.67 | 854.4 | 0.11162 | 21.20 | 0.1267 |
| cruise | 272.24 | 301.5 | 0.02779 | 5.82 | 1.2787 |

Total shaft energy for this trial is 1.4053 Wh (0.0014053 kWh). Compute each row as 2 times power per shaft times duration in hours. Energy excludes battery and drivetrain losses, hotel loads and acceleration. Scale uncertainty, physical fit and behind-hull assumptions from the trial remain open.

**Why the trial energy changed.** This hand estimate uses rounded loads and the original torque transcription. [Phase 2](phase2_open_water.md) revised torque term 31. The corresponding [matched result](phase3_matching.md) is **1.40337 Wh** at 100 mm and P/D 1.0.

---

[Project overview](../README.md) · [Documentation index](status.md) · [Terminal guide](terminal.md)
