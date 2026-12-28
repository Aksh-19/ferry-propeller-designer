# Phase 1 | Model propulsion assumptions

Read after `docs/phase1_pitch_and_hull.md`. Inputs are in `examples/delft372_propulsion.json`. Match each leg to its speed_kn row in the resistance CSV. These are steady operating points. The [crossing definition](phase1_motor_and_crossing.md) supplies the motor limits and durations.

## Evidence and assumptions

NepTech, Delft 372 calm-water validation, Fig. 5, p. 11 (EFD), supplies whole-model resistance. Table 1, p. 4 supplies model dimensions. <https://neptech.co/wp-content/uploads/2025/06/CFD_Report-DELFT_372-Calm-Water-EN.pdf>

A published Delft 372 manoeuvring simulation used two propellers and borrowed an initial wake fraction of 0.0451 from another hull. Its propeller was MARIN4058. This is precedent for a twin-propeller simulation, with no measured wake or thrust deduction established here for Series 5a with B4-70. <https://doi.org/10.1016/j.oceaneng.2022.112265>

Design assumption: one direct-drive motor per demihull, identical propellers and equal thrust in a straight line. Use w=0.05 as a rounded illustrative wake assumption, t=0.05 as a separate illustrative thrust deduction and relative rotative efficiency=1.0. Matching numerical values do not imply a physical equality. Sweep w and t independently over 0, 0.05, 0.10 as sensitivity scenarios. These are exploratory values, not measured uncertainty bounds.

The initial diameter search is a design assumption: 80 to 120 mm in 10 mm steps. At the largest size, each blade tip sweeps 60 mm from the shaft axis. An installation admitting that diameter needs at least 60 mm plus the specified tip clearance to the nearest hull surface along the swept disk and enough shaft immersion at both speeds. Neither shaft position nor that clearance is established by the resistance study. Draft and demihull spacing alone cannot certify fit. Revisit if an optimum hits the imposed diameter bound. Check local propeller Reynolds number when RPM is known.

## Hand check

For total model resistance R, equal loading gives T_req=R/[2(1-t)] per propeller. The inflow speed is VA=V(1-w). Effective towing power for the whole hull is R × V. Shaft power still requires torque and shaft speed.

| Leg | V (m/s) | R (N) | VA (m/s) | Required thrust per propeller (N) | Effective towing power, vessel (W) |
|---|---:|---:|---:|---:|---:|
| harbor | 1.52790 | 3.30 | 1.4515 | 1.7368 | 5.04 |
| cruise | 2.26870 | 11.70 | 2.1553 | 6.1579 | 26.54 |

Checks passed: both speeds match measured rows. Recombining the two propeller thrusts with thrust deduction recovers 3.30 N and 11.70 N.

See the [100 mm trial](phase1_trial_propeller.md) for the first load estimate.

---

[Project overview](../README.md) · [Documentation index](status.md) · [Terminal guide](terminal.md)
