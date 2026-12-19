# Eight pitfalls and how to spot them in a manuscript

**P1 — Over-acceleration changes the ranking.** Stability orderings measured at high temperature can invert at operating temperature (e.g. multi-cation compositions reverse below ~100 °C; Zhao et al., Nat. Commun. 2021). *Cues:* one harsh stress level; lifetime extrapolated to field years; composition ranking from ≥ 85 °C tests applied to operation.

**P2 — Reversible loss contaminates labels.** Ion redistribution and light-activated traps cause losses that recover in the dark. *Cues:* continuous-illumination T80 with no dark-recovery check; "burn-in" excluded without definition.

**P3 — Heterogeneous literature labels.** Pooled literature lifetimes mix protocols, stacks and end points; in the Perovskite Database the source paper explains ~63 % of lifetime variance vs ~14 % for composition. *Cues:* dataset assembled from papers; protocol not a model input; "T80" from mixed definitions.

**P4 — Leakage.** Near-duplicates (same paper, batch, composition, ageing curve) on both sides of a random split. *Cues:* random K-fold on database records; sliding windows of one ageing curve split randomly; very high R² on literature lifetimes.

**P5 — Efficiency objective, stability afterwards.** The optimiser targets PCE or a film-quality proxy; stability shown for the champion only. *Cues:* acquisition function or loss contains no stability term; one ageing curve for the final device.

**P6 — Unvalidated proxies.** Film colour/PL/absorbance decay without contacts or bias. *Cues:* "stability" of bare films; no proxy–device correlation.

**P7 — Simulated stability.** Device simulation (SCAPS-1D, drift–diffusion) surrogates without a degradation model. *Cues:* thickness/doping optimisation called "stable design"; no ageing data at all.

**P8 — Small samples, champions, no uncertainty.** Identical devices aged together typically differ ~1.7×; ~9 devices per arm are needed to detect a 2× gain. *Cues:* n = 1 per condition; no error bars; dozens of descriptors for tens of samples; best of many models reported without nested validation.

**P9: Design rules from a small, confounded chemical space.** SHAP or feature-importance "rules" learned from tens of molecules often collapse onto one chemical class: the top features are proxies for "is it compound family X". The number of independent chemistries, not the number of films, sets the evidence. *Cues:*
- descriptors are constant within each compound;
- top features coincide with one functional group;
- fewer than about 10 distinct molecules carry the favourable feature value;
- no leave-one-class-out test.
