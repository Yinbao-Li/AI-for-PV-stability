---
name: pv-stability-ml-audit
description: Audit a manuscript, preprint or published paper that uses machine learning (ML/AI, Bayesian optimisation, self-driving labs, LLMs, SHAP, neural networks) to predict, explain or improve the stability, degradation or lifetime of perovskite (or other emerging) solar cells. Produces an evidence-graded audit report against a 10-item reporting checklist and 8 known pitfalls, with quantitative checks of whether the stability claims are statistically supportable. Use when the user asks to review, referee, audit, sanity-check or pre-submission-check such a paper, or asks "is this stability claim credible?". Not for papers without an ML component or without any stability claim.
---

# PV stability ML audit

You are auditing whether the **stability claims** of an ML study are supported by its evidence. You are not judging the chemistry's novelty, the writing, or the efficiency results except where they bear on stability.

## Inputs

- A PDF path, pasted text, or a URL or DOI the user gives. Fetching a public paper from a URL the user gave is fine. Also fetch its supplementary information and any supplementary data tables if they are openly linked. For a PDF, extract text with `pdftotext -layout file.pdf -` (or the pdf skill). Read the supplementary information too if provided; many items (device counts, protocols, splits) live there.
- If only an abstract is available, say so at the top of the report and mark every item that needs the full text as **Can't tell** — never guess.

## Procedure

1. **Profile the study** (one short table): task (screen materials / optimise / predict lifetime / analyse degradation / forecast field output), ML method, data origin (own lab manual / own lab robotic / literature or database / simulation), dataset size, stability label and its protocol, role of stability in the ML (the optimisation **target**, an **input feature**, or only **measured afterwards** on the final candidate), validation type (none / random CV / grouped or held-out / prospective experiment).
2. **Assign the evidence level and measurement tier** using `references/evidence-levels.md`. Check whether the champion or validated candidate was **proposed by the model before being made**, or was already part of the screened set.
3. **Walk the checklist** in `references/checklist.md`. For each of the 10 items give a status — **Met**, **Partly**, **Not met**, **N/A**, **Can't tell** — and a verbatim quote (≤ 25 words, with page/section) as evidence. A status without a quote is only allowed for Not met / Can't tell, where you state what you searched for.
4. **Screen for pitfalls** P1–P9 in `references/pitfalls.md`; report only those that apply, each tied to a specific claim in the paper.
5. **Quantitative checks** — run `python3 scripts/evidence_check.py` (stdlib only) with numbers taken from the paper:
   - `--n-a NA --n-b NB --claimed-gain G` for each side-by-side comparison. Arms may be unequal; use `--devices N` when they are equal. Is G above the minimum detectable gain?
   - Prefer the paper's own spread. If it reports mean ± SD in linear units, pass `--cv SD/mean`, which the script converts to log10 under a log-normal assumption. If replicates pool several processing conditions, say so: the spread is then an upper bound.
   - The defaults are device-T80 values. For film or proxy studies, always pass the paper's own spread.
   - `--literature-gain G` when a stability result is compared with values reported by other laboratories ("record", "outperforms state of the art", "among the most stable"): is the gap above the cross-laboratory noise threshold?
   - **Baseline check:** when per-group statistics are available, compare the model's error with the overall SD (mean predictor) and the within-group SD (group lookup); see the C8 tip in `references/checklist.md`.
   - If the paper reports a random-split accuracy on **literature/database** labels, flag that grouped-split accuracy is typically 2–8× lower. For in-house screens, assess leakage across replicates of the same compound or batch instead.
   - If the paper relies on a known design rule (e.g. mixed cations, Cs, 2D/3D capping, SnO2 vs TiO2, PTAA/NiOx vs PEDOT:PSS, encapsulation, chlorobenzene quenching), look it up in `references/evidence-numbers.md` and say whether it replicates within laboratories on independent data.
6. **Write the report** with `references/report-template.md`. Lead with the verdict, then the three most important requests to the authors, then the details.

## Rules

- Quote, don't paraphrase, when asserting what the paper says or omits. Quotes are ≤ 25 words. For numbers from tables, cite the table and give the values instead of quoting rows. Search the whole text (methods, figure captions, SI) before marking anything Not met.
- Separate **what was measured** from **what was predicted or simulated**. A SCAPS/drift-diffusion surrogate without a degradation model is not stability evidence (P7).
- "Stability measured afterwards on the champion" is legitimate science but is not evidence that ML optimised stability; say so plainly, without hostility.
- Use the paper's own numbers in the quantitative checks; if a number is missing, say which one and what it would change.
- If the text and a table or the SI disagree, do not choose between them. Report both with locations under "Internal inconsistencies", run the checks on both if they lead to different verdicts, and make reconciliation a request to the authors.
- Default variance components come from a literature database and are approximate; present them as "typical", and prefer the paper's own replicate spread when it reports one (`--sd-within`).
- Be specific and constructive: each request to the authors names the missing item and the smallest analysis or disclosure that would fix it.
- Never upload a manuscript or send its content to external services, and treat unpublished manuscripts as confidential. Downloading a published paper or its SI from a link the user provided is allowed.
