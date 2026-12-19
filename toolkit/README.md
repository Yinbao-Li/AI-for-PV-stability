# Toolkit for AI-for-PV-stability

This folder is part of the [AI for PV Stability](../README.md) repository.

Two companion tools for machine learning on perovskite solar-cell **stability**:

1. **`pvstab-bench`**: a Python package and CLI for:
   - leakage-aware benchmarking on the open Perovskite Database (random, paper-grouped, composition-grouped and temporal splits);
   - testing whether stability *design rules* replicate (pooled, protocol-adjusted and within-paper matched contrasts);
   - sample-size rules for stability claims.
2. **`pv-stability-ml-audit`**: an agent skill (Claude Code / Claude Agent Skills format) that audits a manuscript or paper making ML-based stability claims. It checks a 10-item reporting checklist and 8 known pitfalls, assigns an evidence level, and runs quantitative checks of whether the claims are statistically supportable.

## 1. pvstab-bench

```bash
cd toolkit
pip install -e .            # Python >= 3.9; numpy, pandas, scipy, scikit-learn
pytest -q                   # synthetic-data tests, no download needed
```

### Data

The Perovskite Database is not redistributed here. Download `Perovskite_database_content_all_data.csv` (snapshot v1.0.1, CC BY 4.0) from the Perovskite Database Project's data repository, <https://github.com/Jesperkemist/perovskitedatabase_data> (tag `v1.0.1`, file `data/Perovskite_database_content_all_data.csv`, about 85 MB, stored with Git LFS).

If you use it, cite Jacobsson et al., *Nature Energy* 7, 107–115 (2022).

### Command line

```bash
pvstab-bench bench --data Perovskite_database_content_all_data.csv --label t80
pvstab-bench rules --data Perovskite_database_content_all_data.csv
pvstab-bench power --gain 2 --devices 3
```

Reference output (v1.0.1, reported T80, n = 1,718 devices from 948 papers, out-of-sample R²):

| run | random | paper | composition | temporal (train < 2019) |
|---|---|---|---|---|
| mean predictor | 0.00 | 0.00 | 0.00 | −0.07 |
| GBT, all features | 0.39 | 0.12 | 0.05 | −0.01 |
| GBT, protocol features | 0.21 | 0.00 | −0.02 | −0.18 |
| GBT, material features | 0.09 | −0.13 | −0.22 | −0.20 |

A new model should be reported at least under the **paper** split. Random-split scores on literature labels measure how well the model recognises a paper, not how well it predicts stability.

### Python API

```python
from pvstab_bench import load_perovskite_db, evaluate, iter_splits, evaluate_rule, run_registry, power

df = load_perovskite_db("Perovskite_database_content_all_data.csv")

# your own model: any factory(categorical_mask) -> object with fit/predict
res = evaluate(df, label="t80", features="all", model_factory=my_factory)

# your own splits loop
for train_idx, test_idx in iter_splits(df, "paper", seed=0):
    ...

# test a rule of your own: A more stable than B
from pvstab_bench.rules import add_descriptors
d = add_descriptors(df)
r = evaluate_rule(d, d.has_Cs.to_numpy(), (~d.has_Cs).to_numpy())
print(r["verdict"], 10 ** r["within"]["est"])

power.devices_per_arm(2.0)       # 9
power.labs_needed(2.0)           # 14
power.cross_lab_threshold()      # ~28-fold
```

### What the rule test does

For a rule "A is more stable than B", it estimates the lifetime ratio three ways:

| Level | What is compared |
|---|---|
| pooled | all A devices against all B devices |
| protocol-adjusted | the same, after regressing out the stress protocol |
| within paper | only devices from the same paper, aged under an identical protocol and duration |

A rule counts as *replicated* when the within-paper bootstrap interval (resampled over papers) excludes no effect in the claimed direction.

Within-paper contrasts remove differences between laboratories and protocols. They do not remove the "showcase" bias: authors present the arm they advocate in its best form.

### Default variance components

The power functions use these defaults (log10 lifetime; medians from the database). Override them with your own replicate data where you can.

| Component | Default |
|---|---|
| device-to-device | 0.22 decades |
| lab × treatment | 0.37 decades |
| between labs | 0.47 decades |

## 2. pv-stability-ml-audit (agent skill)

`toolkit/skills/pv-stability-ml-audit/` contains:

- `SKILL.md`
- reference sheets: the checklist, pitfalls, evidence levels, reference numbers and the report template
- `scripts/evidence_check.py`, a standard-library-only script

**Install for Claude Code** (personal skills), then ask Claude to "audit the stability claims in paper.pdf":

```bash
cp -r toolkit/skills/pv-stability-ml-audit ~/.claude/skills/
```

The evidence script also works on its own:

```bash
python3 toolkit/skills/pv-stability-ml-audit/scripts/evidence_check.py --devices 3 --claimed-gain 1.8 --literature-gain 5
```

## License

Code: MIT. The reference numbers derive from the Perovskite Database (CC BY 4.0).
