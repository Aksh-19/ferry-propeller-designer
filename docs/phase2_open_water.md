# Phase 2 | B4-70 open-water calculator

Run from the repository root in PowerShell:

    .\.venv\Scripts\python.exe src/open_water.py --diameter-m 0.1 --pitch-ratio 1 --rpm 1200 --inflow-m-s 1.2
    .\.venv\Scripts\python.exe -m unittest discover -s tests -p test_open_water.py -v

The solver and tests use the Python standard library. The optional results/plot_b4_70.py reproduces the included PNG with matplotlib. The importable function src.open_water.open_water accepts keyword arguments in SI units except rpm. Results are per propeller. The inflow is water speed at the propeller after any wake adjustment.

## Data and model

Original reference: Oosterveld and van Oossanen (1975), Table 5, baseline section Reynolds number 2 million, https://doi.org/10.3233/ISP-1975-2225102 . The series polynomial is a sum of C times J^s times (P/D)^t times (AE/A0)^u times Z^v. Checked all 39 thrust and 47 torque terms between Carlton, Marine Propellers and Propulsion, Table 6.6 (printed p. 106) and Chalmers DEToSC Appendix B. For B4-70 only, substitute Z=4 and AE/A0=0.70 and sum weights with identical s,t. The supplied CSV stores the resulting weights; diameter, pitch and operating point remain adjustable. No scans included. Third-party reuse terms unconfirmed.
- Carlton: https://cembercikutuphanesi.biz.tr/propeller/Marine%20Propellers%20and%20propulsion%20%28CARLTON%29%20.pdf#page=129
- Chalmers: https://publications.lib.chalmers.se/records/fulltext/238793/238793.pdf

One difference in the retrieved tables: torque term 31 at exponents (0,6,1,1). Adopted Carlton's -0.00142121; the Phase 1 transcription used -0.00141221. At P/D=1 the resulting KQ change is -0.0000252, about -0.07% at J=0.60. Phase 1 thrust and RPM are unaffected. Torque, shaft power and crossing estimates from Phase 1 retain their status as preliminary estimates.

## Worked check and limits

At D=0.1 m, 1200 RPM=20 rev/s, VA=1.2 m/s and density 1000 kg/m3, J=0.6. The published chart reading KT ~0.23 and 10KQ ~0.37 gives thrust 40*0.23=9.2 N, torque 4*0.037=0.148 N m and power 2*pi*20*0.148=18.60 W. The calculator returns 9.0221 N, 0.14908 N m and 18.7338 W. The dimensional test carries a reading allowance of 0.01 in the printed ordinate into each dimensional result.

For the chart overlay see results/b4_70_comparison.png and data/b4_70_chart_checks.csv. The comparison marks are approximate visual readings. Steelandt Fig. 2.8 (PDF p. 34, reproducing Helma Fig. 1, https://doi.org/10.3390/jmse8030211) supplies the rounded regression check at J=0.60. Smogeli, Fig. 2.1 and Table 2.2 (PDF p. 32), supplies a separate published example at the same blade and pitch ratios: https://assor.folk.ntnu.no/PhD%20Thesis/Smogeli_PhD_Thesis.pdf#page=32 . Its characteristic is linked to the earlier van Lammeren series and uses a 4 m example diameter. It is a comparison curve rather than an exact transcription target for the 1975 fit. Its torque curve differs: at J=0.90 it gives roughly 10KQ=0.215 versus about 0.169 from the fit. The difference exceeds a visual reading allowance of 0.01; do not tune the fit to hide it. This affects confidence in cruise power estimates.

Project scope: P/D 0.6 to 1.4 and forward motoring within J=0 to 1.6, additionally requiring positive KT and KQ and efficiency <=1. These checks do not establish experimental accuracy across the whole range. Calculations use the reference-Re coefficients. The earlier 100 mm trial has much lower section Reynolds number (roughly 0.14 to 0.23 million), so measured model-scale efficiency and torque remain uncertain.

## Handoff

Five unittest methods passed on Linux Python 3.12.16. Windows Python 3.11.9 rerun pending. Next verification step is to digitize the 1975 fitted torque curve at J near 0.86 and 0.92 and cross-check another pitch ratio before interpreting motor feasibility. Phase 3 then solves for RPM at each leg's required thrust.
