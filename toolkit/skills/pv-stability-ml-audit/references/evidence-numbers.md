# Reference numbers (Perovskite Database v1.0.1 re-analysis)

Source: re-analysis of 6,987 devices with stability records in the Perovskite Database (Jacobsson et al., Nat. Energy 2022, CC BY 4.0), reproducible with the `pvstab-bench` package in this repository (`pvstab-bench bench`, `pvstab-bench rules`). Values are medians; treat them as typical, not universal.

**Scope warning:** all numbers refer to **device** lifetimes (T80, mostly from literature).
- For **film or proxy** studies, use the paper's own replicate spread (`--cv` or `--sd-within`) in `evidence_check.py`, and present rule-table comparisons as indicative only.
- The split-inflation figures apply to **literature/database** data. For in-house screens, the analogous risk is leakage across replicates of the same compound or batch: compute it, don't quote these numbers.

## Variance components (log10 lifetime)

| Quantity | Value | Fold |
|---|---|---|
| Identical devices aged together, same paper (device-to-device) | 0.22 decades | 1.7× |
| Same contrast's effect across papers (lab × treatment, τ) | 0.37 decades | 2.4× |
| Same nominal device + protocol between papers | 0.47 decades | 3.0× |

Consequences (α = 0.05, power 0.8):
- 2× gain, one lab, side by side: **9 devices per arm**. With 3 per arm the minimum detectable gain is ~3.2×; with 1 per arm no meaningful test is possible.
- 2× gain shown to generalise: **~14 independent labs** (6 devices/arm each).
- A real 2× effect is observed with the opposite sign in **~22 %** of new labs.
- One device vs one literature value from another lab: the gap must exceed **~28×** to beat lab noise.

## Split inflation (reported T80, gradient-boosted trees)

| Split | R² |
|---|---|
| Random 5-fold | 0.39 |
| Grouped by paper | 0.12 |
| Grouped by composition | 0.05 |
| Temporal (train < 2019) | −0.01 |
Material descriptors alone: 0.09 random → −0.13 grouped by paper.

## Do common design rules replicate? (within-paper matched contrasts, extrapolated T80)

| Rule (A > B) | Within-paper effect | Papers favouring A | Verdict | Pooled → protocol-adjusted |
|---|---|---|---|---|
| PTAA or NiOx > PEDOT:PSS (p-i-n) | 3.8× | 11/13 | replicated | 1.9× → 1.5× |
| SnO2 > TiO2 ETL (n-i-p) | 3.2× | 13/17 | replicated | 1.1× → 1.05× |
| Inorganic/no HTL > Spiro-MeOTAD (n-i-p) | 3.0× | 16/18 | replicated | 4.2× → 2.1× |
| Encapsulated > unencapsulated | 2.8× | 18/25 | replicated | 1.4× → 1.15× |
| Cs-containing > Cs-free | 2.7× | 35/40 | replicated | 1.2× → 1.2× |
| 2D/3D or 2D-capped > pure 3D | 2.6× | 28/32 | replicated | 2.3× → 1.4× |
| Mixed > single A-site cation | 2.6× | 66/77 | replicated | 1.4× → 1.15× |
| Perovskite additive > none | 2.4× | 255/292 | replicated | 1.3× → 1.2× |
| MA-free > MA under heat (≥ 60 °C) | 1.5× | 4/6 | not resolved | 3.1× → 1.8× |
| BCP interlayer > none (p-i-n) | 1.3× | 5/11 | not resolved | 1.05× → 1.2× |
| Chlorobenzene > other antisolvents | 1.0× | 5/10 | not resolved | 1.45× → 1.05× (confounded) |
| DMF:DMSO > DMF | 1.0× | 4/7 | not resolved | 1.15× → 1.05× |
| MA ≥ MA-free at ≤ 40 °C | 0.8× | 10/27 | not resolved | 0.6× → 0.7× |
| Higher initial PCE → more stable | ρ = 0.34 within paper | 308/440 | holds within labs only | pooled ρ = 0.05 |

Interpretation: architecture/composition rules replicate *within* laboratories but shrink to ~1.2× across laboratories; within-paper effects include a "showcase" component (the advocated arm is presented at its best: 2.5× when it also wins on efficiency vs 1.8× when it does not). Process rules mined from pooled literature did not replicate.
