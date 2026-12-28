# Phase 1 | Trial propeller operating points

For the 2.47 m Delft 372 case, use the middle B4-70 candidate: 100 mm diameter and pitch ratio 1.0. Water density 1000 kg/m3 and kinematic viscosity 1.0e-6 m2/s are illustrative freshwater properties. Use the existing two-shaft assumptions, measured hull rows and unit relative rotative efficiency.

| Leg | Required thrust per shaft (N) | Inflow (m/s) | J | RPM | Torque per shaft (N m) | Power per shaft (W) | Approx. Re at 0.75R |
|---|---:|---:|---:|---:|---:|---:|---:|
| harbor | 1.7368 | 1.4515 | 0.92102 | 945.6 | 0.03838 | 3.80 | 143519 |
| cruise | 6.1579 | 2.1553 | 0.86295 | 1498.5 | 0.12221 | 19.18 | 225596 |

## Reproduce the estimate

Coefficient source: Appendix B, Tables B.1 and B.2, <https://publications.lib.chalmers.se/records/fulltext/238793/238793.pdf> . At four blades, expanded area ratio 0.70 and P/D=1.0 the 39 thrust terms and 47 torque terms reduce to two cubics in J. Coefficients below run from constant to cubic.

- KT: 0.4547393104, -0.270352602, -0.2345217898, 0.08080069348
- KQ: 0.06756360264, -0.034710738904, -0.0308676948, 0.007732114712

For each trial J set n=VA/(JD) in revolutions per second. Bisect J between 0.60 and 1.00 until rho × n^2 × D^4 × KT equals required thrust. At the solution, Q=rho × n^2 × D^5 × KQ, shaft power=2 × π × n × Q, and RPM=60 × n. Both solutions bracketed successfully. Unrounded thrust residuals were below 1e-9 N; this checks the numerical solve only. At J=0.60 the polynomials give KT=0.2256 and KQ=0.03729 after rounding, consistent with the earlier single chart point.

## Scale limitation

The regression uses Re=2 million. Estimate local Reynolds number as c × sqrt(VA^2+(0.75 × π × n × D)^2)/nu. From the original geometry table interpolate the 0.70R and 0.80R chord factors (2.144 and 1.970), giving c about 0.0360 m at 0.75R. Source: Oosterveld and van Oossanen (1975), Table 1, <https://doi.org/10.3233/ISP-1975-2225102> . Actual model estimates fall well below the reference Re. No Reynolds correction applied. Treat the results as preliminary nominal loads with unresolved scale error. Diameter fit remains unverified.

These preliminary torque and power values use the original transcription. See the [coefficient correction](phase2_open_water.md) and [matched operating points](phase3_matching.md) for the current values.

---

[Project overview](../README.md) · [Documentation index](status.md) · [Terminal guide](terminal.md)
