# Reporting checklist for ML studies with stability claims

Each item: what counts as **Met**, typical **Partly**, and red flags. Pitfall codes refer to `pitfalls.md`.

| # | Item | Pitfalls |
|---|------|----------|
| C1 | Role of stability in the ML is stated: target, input feature, or measured only on the final candidate | P5 |
| C2 | Stability label defined exactly (metric, end point, time) with the full stress protocol (ISOS code or equivalent: temperature, light, atmosphere, bias, encapsulation) | P1, P3 |
| C3 | Reversible loss addressed: recovery after a defined dark rest reported, or explicitly stated as not measured | P2 |
| C4 | Accelerated tests: ≥ 2 stress levels and an acceleration model, with a check for ranking inversion | P1 |
| C5 | Proxies (film colour, PL, absorbance, XRD) calibrated against device-level lifetime, or stated as uncalibrated | P6 |
| C6 | Train/test split described; grouped (batch, composition family, laboratory/paper) or prospective validation for any claim of prediction | P4 |
| C7 | Number of independent devices behind every stability number, with spread | P8 |
| C8 | Non-ML baseline (expert choice, random/grid search, mean predictor) and uncertainty on predictions | P8 |
| C9 | Measured vs computed vs simulated stability distinguished in title and abstract | P7 |
| C10 | Raw ageing time series and code released in a FAIR repository with protocol metadata | P2, P3 |

## Detail

**C1 Met:** "the acquisition function maximised T80 under 85 °C" or "stability was only assessed for the optimised composition". **Partly:** multi-objective claimed but stability weight or metric unclear. **Red flag:** title says "ML-designed stable X" while the ML target was PCE.

**C2 Met:** "ISOS-L-2I, 1 sun white LED, 65 °C, N2, MPP, encapsulated; T80 from MPP trace". **Partly:** conditions given but end-point/metric ambiguous (T80 vs retention at t; initial vs post-burn-in reference). **Red flag:** "ambient", "air", "under illumination" without temperature, humidity or load.

**C3 Met:** recovery after dark storage quantified, or ISOS-LC cycling used. **N/A:** the end point is a chemically irreversible transformation verified directly (e.g. conversion to PbI2 confirmed by XRD), or the study makes no lifetime claim. **Red flag:** continuous-light T80 used as an irreversible material property.

**C4 Met:** two or more temperatures/intensities, Arrhenius or similar fit with its validity range. **N/A:** a single stress level **and** conclusions explicitly limited to that condition. **Partly:** a single stress level, no conversion to field life, but rules or rankings generalised beyond the test condition. **Red flag:** single 85 °C test converted to years of field life.

**C5 Met:** correlation (r, ρ or rank agreement) between proxy and device T80 on ≥ 5 samples. **Red flag:** film colour-change lifetime reported as "device stability".

**C6 Met:** split unit named and appropriate, or prospective experiments on new candidates. Choose the split unit by data origin:
- **literature/database:** by paper or laboratory;
- **in-house screens:** by compound or composition family, not by film or device, because descriptors are constant within a compound;
- **robotic batches:** by batch;
- **time series:** by device.

**C6 Partly:** held-out set but random at device level. **Red flag:** random K-fold on literature/database records, or on repeated measurements of the same device/curve; R² > 0.9 on literature lifetimes.

**C7 Met:** "n = 8 devices per condition, median and IQR shown". **Red flag:** single champion ageing curve; "representative device".

**C8 Met:** ML proposal compared with random/expert/grid selection at equal budget, prediction intervals given. **Red flag:** only ML-vs-ML model comparison.

**C9 Met:** abstract says "simulated" or "predicted" where applicable. **Red flag:** "stability" in the title for an SCAPS-only or DFT-only study.

**C10 Met:** DOI-minted repository with time series. **Partly:** "available on request", or only summary numbers.

**C8 tip:** compute a mean-predictor baseline yourself when the paper gives per-group means, SDs and n. Compare:
- the overall SD of the label, which is what a mean predictor scores;
- the pooled within-group SD, which is what a lookup table of group identity scores;
- the model's RMSE.

If the RMSE is not clearly below the within-group SD, the model may be memorising groups.
