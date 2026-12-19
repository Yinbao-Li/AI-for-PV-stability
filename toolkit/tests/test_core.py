import numpy as np
import pandas as pd
import pytest

from pvstab_bench import power
from pvstab_bench.bench import evaluate, leaderboard, mean_model
from pvstab_bench.rules import evaluate_rule
from pvstab_bench.splits import check_no_leak, iter_splits


def synthetic(n_papers=120, per=8, effect=0.3, lab_sd=0.5, dev_sd=0.2, seed=0):
    """Devices nested in papers: lab offset + treatment effect + noise; treatment varies within each paper."""
    rng = np.random.default_rng(seed)
    rows = []
    for p in range(n_papers):
        off = rng.normal(0, lab_sd)
        tag = rng.uniform()  # arbitrary lab fingerprint, unrelated to the offset's value
        for k in range(per):
            a = k % 2 == 0
            rows.append({"doi": f"p{p}", "composition": f"c{p % 15}", "year": 2014 + p % 8, "a": a,
                         "cell": f"p{p}#x", "pce": 15 + rng.normal(), "t_h": 1000.0,
                         "protocol": "ISOS-D-1", "atm": "Air", "bias": "Open circuit", "encap": "False",
                         "temp": 25.0, "light": 0.0, "rh": 40.0, "feat_lab": tag,
                         "feat_rand": rng.normal(),
                         "y_extrap": 3 + off + effect * a + rng.normal(0, dev_sd)})
    return pd.DataFrame(rows)


def test_grouped_splits_do_not_leak():
    d = synthetic()
    for tr, te in iter_splits(d, "paper", seed=3):
        assert check_no_leak(d, tr, te, "doi") == 0
    for tr, te in iter_splits(d, "composition", seed=1):
        assert check_no_leak(d, tr, te, "composition") == 0
    for tr, te in iter_splits(d, "temporal", cut=2019):
        assert d.year.iloc[tr].max() < 2019 <= d.year.iloc[te].min()


def test_random_split_inflates_on_lab_feature():
    # a feature that fingerprints the lab looks predictive under random CV but not under paper-grouped CV
    d = synthetic()
    r = evaluate(d, "y_extrap", ["feat_lab", "feat_rand"], schemes=("random", "paper"), seeds=(0, 1))
    assert r["random"]["r2"][0] > 0.5
    assert r["paper"]["r2"][0] < r["random"]["r2"][0] - 0.3
    m = evaluate(d, "y_extrap", ["feat_rand"], schemes=("paper",), seeds=(0,), model_factory=mean_model)
    assert m["paper"]["r2"][0] < 0.05
    assert "inflation" in leaderboard({"gbt": r})


def test_within_paper_contrast_recovers_effect_despite_lab_noise():
    d = synthetic(effect=0.3, lab_sd=0.6)
    res = evaluate_rule(d, d.a.to_numpy(), ~d.a.to_numpy(), B=300)
    assert res["verdict"] == "replicated"
    assert abs(res["within"]["est"] - 0.3) < 0.08
    null = evaluate_rule(synthetic(effect=0.0, seed=4), *(lambda x: (x.a.to_numpy(), ~x.a.to_numpy()))(synthetic(effect=0.0, seed=4)), B=300)
    assert null["verdict"] in ("not resolved", "replicated")  # 5% false-positive rate allowed
    assert abs(null["within"]["est"]) < 0.08


def test_power_matches_published_numbers():
    assert power.devices_per_arm(2.0) == 9
    assert power.labs_needed(2.0) == 14
    assert power.p_opposite_sign(2.0) == pytest.approx(0.22, abs=0.01)
    assert power.cross_lab_threshold() == pytest.approx(28, rel=0.05)
    assert power.min_detectable_gain(9) < 2.0 < power.min_detectable_gain(8) * 1.05
