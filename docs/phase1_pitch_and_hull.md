# Phase 1 | Pitch range and hull resistance

## Design decisions

Use the Delft 372 towing model at its published size for the first numerical case. Use the full catamaran resistance once. Split the required thrust across shafts only after selecting shaft count and thrust deduction.

Keep B4-70 (four blades, expanded area ratio 0.70) as the first family. Oosterveld and van Oossanen (1975), section 2, gives an overall B-series pitch ratio span of 0.5 to 1.4. A reproduced family-specific chart includes 0.5 and 1.4. For the first search use 0.6 <= P/D <= 1.4, starting at 0.6, 0.8, 1.0, 1.2 and 1.4. These are project search choices. A plotted regression curve does not establish which models were individually tank-tested. Flag an optimum at either search boundary.
- Original regression: https://doi.org/10.3233/ISP-1975-2225102
- Family chart: Figure 46, printed p. 72 (PDF p. 94), https://www.vliz.be/imisdocs/publications/26/410426.pdf#page=94
- Helma, Figure 1, comparison of published B4-70 curves: https://doi.org/10.3390/jmse8030211

## Hull data manifest

File: data/delft372_series5a_resistance.csv. Tanguy Teulet, NepTech, CFD Validation Study: DELFT 372 - Calm Water. Figure 5, printed p. 11, upper numerical table, EFD column and speed in knots. The six rows are direct transcriptions of reported experimental values. The m/s column uses knots times 1852/3600 and is rounded to five decimals. The original speed precision remains two decimal places in knots. No curve digitization or CFD values. No speed extrapolation.
- Source: https://neptech.co/wp-content/uploads/2025/06/CFD_Report-DELFT_372-Calm-Water-EN.pdf#page=11
- Original test attribution: van 't Veer (1998), TU Delft report 1129. NepTech section 1 identifies Series 5a, measurements 2607 to 2615. Individual runs have not been matched to the six rows. https://research.tudelft.nl/en/publications/experimental-results-of-motions-hydrodynamic-coefficients-and-wav/
- Table 1, p. 4, EFD configuration: waterline length 2.47 m, displacement 0.087 m3 in the report's half-configuration convention, draft 0.177 m, overall beam 0.82 m and maximum single-hull beam 0.24 m. Assuming equal symmetric demihulls, centerline spacing inferred from the rounded beams is 0.58 m (s/L about 0.235). Direct spacing and measurement uncertainty await confirmation from the original test report.
- Use Figure 5 caption and plotted axis for the force convention: total resistance of the catamaran in N. The half-configuration convention on p. 4 concerns hydrostatics.
- Rights: no explicit redistribution license verified for the source documents. Source PDFs and figures are excluded. The project MIT license applies to original code.

## Proposed route check points

Harbor: 2.97 kn, 3.30 N. Cruise: 4.41 kn, 11.70 N. Both are measured rows. Using effective towing power R*V gives about 5.04 W and 26.54 W respectively for the model. The route labels are illustrative. Shaft power and crossing energy require further assumptions.

## Handoff

The CSV has six strictly increasing, positive speeds and loads. Keep data/sources.md for the first propeller check. The next task is to choose shaft count, a defensible propeller diameter envelope and hull interaction assumptions at this model scale. Check propeller Reynolds number against the B-series reference once a diameter and operating speed are available. Motor sizing, leg durations and full-scale extrapolation remain open.
