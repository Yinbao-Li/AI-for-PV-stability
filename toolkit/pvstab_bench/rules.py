"""Test a stability design rule ("A is more stable than B") at three levels of evidence.

naive     pooled difference of mean log10 lifetime between A and B devices
adjusted  coefficient of A after regressing out the stress protocol (protocol, temperature, light, humidity,
          atmosphere, encapsulation, bias, log test time)
within    matched within-paper contrast: only devices from the same paper aged under an identical protocol and
          duration are compared; paper-level effects are averaged, with a bootstrap CI over papers

A rule is called *replicated* when the within-paper CI excludes 0 in the claimed direction, *reversed* when it
excludes 0 in the opposite direction, *not resolved* otherwise, and *untestable* with < ``min_papers`` papers.
Effects are in decades (log10); 10**effect is the fold change.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd
from scipy.stats import binomtest


def _first(x):
    return str(x).split(";")[0].split("|")[0].strip()


def add_descriptors(df: pd.DataFrame) -> pd.DataFrame:
    """Add boolean/categorical descriptors used by the built-in rule registry (needs raw database columns)."""
    d = df.copy()
    A = d.Perovskite_composition_a_ions.astype(str)
    d["n_a_ions"] = A.map(lambda x: len([i for i in x.split(";") if i.strip() and i.strip() != "nan"]))
    for ion in ("MA", "FA", "Cs"):
        d[f"has_{ion}"] = A.str.contains(rf"\b{ion}\b")
    d["htl1"] = d.HTL_stack_sequence.astype(str).map(_first)
    d["etl_seq"] = d.ETL_stack_sequence.astype(str)
    d["back_last"] = d.Backcontact_stack_sequence.astype(str).map(lambda x: x.split("|")[-1].strip())
    d["additive"] = d.Perovskite_additives_compounds.astype(str)
    d["solvent"] = d.Perovskite_deposition_solvents.astype(str).map(lambda x: x.split(">>")[0].strip())
    d["quench"] = d.Perovskite_deposition_quenching_media.astype(str)
    d["is_2d3d"] = (d.Perovskite_dimension_3D_with_2D_capping_layer == True) | (d.Perovskite_dimension_2D3D_mixture == True)  # noqa: E712
    d["is_3d_only"] = (d.Perovskite_dimension_3D == True) & ~d.is_2d3d  # noqa: E712
    d["lead_based"] = ~d.Perovskite_composition_leadfree.astype(str).eq("True")
    d["T_test"] = pd.to_numeric(d.Stability_temperature_range.map(_first), errors="coerce")
    d["rh_test"] = pd.to_numeric(d.Stability_relative_humidity_average_value.map(_first), errors="coerce")
    return d


@dataclass
class Rule:
    id: str
    statement: str
    a: callable            # df -> bool Series (favoured arm)
    b: callable            # df -> bool Series (comparison arm)
    scope: callable = lambda d: pd.Series(True, index=d.index)
    match_encapsulation: bool = True   # False when encapsulation itself is the factor
    sources: list = field(default_factory=list)


INORG_HTL = r"NiO|CuSCN|CuI|Cu2O|CuO|MoO|NiMg|CuGaO|CoO"
REGISTRY = [
    Rule("R1", "Mixed A-site cations > single cation", lambda d: d.n_a_ions >= 2, lambda d: d.n_a_ions == 1, lambda d: d.lead_based),
    Rule("R2", "Cs-containing > Cs-free (multi-cation)", lambda d: d.has_Cs & (d.n_a_ions >= 2), lambda d: ~d.has_Cs & (d.n_a_ions >= 1),
         lambda d: d.lead_based & (d.has_FA | d.has_MA)),
    Rule("R3", "MA-free > MA-containing under heat (>=60 C)", lambda d: ~d.has_MA, lambda d: d.has_MA, lambda d: d.lead_based & (d.T_test >= 60)),
    Rule("R4", "MA-containing >= MA-free at <=40 C", lambda d: d.has_MA, lambda d: ~d.has_MA, lambda d: d.lead_based & (d.T_test <= 40)),
    Rule("R5", "2D/3D or 2D-capped > pure 3D", lambda d: d.is_2d3d, lambda d: d.is_3d_only, lambda d: d.lead_based),
    Rule("R6", "Perovskite additive > none", lambda d: ~d.additive.isin(["nan", "Undoped", "Unknown"]),
         lambda d: d.additive.isin(["Undoped", "nan"]), lambda d: d.lead_based),
    Rule("R7", "SnO2 ETL > TiO2 ETL (n-i-p)", lambda d: d.etl_seq.str.startswith("SnO2"), lambda d: d.etl_seq.str.startswith("TiO2"),
         lambda d: d.Cell_architecture.astype(str).eq("nip")),
    Rule("R8", "Inorganic or no HTL > Spiro-MeOTAD (n-i-p)", lambda d: d.htl1.str.contains(INORG_HTL) | d.htl1.eq("none"),
         lambda d: d.htl1.eq("Spiro-MeOTAD"), lambda d: d.Cell_architecture.astype(str).eq("nip")),
    Rule("R9", "Carbon back contact > Au/Ag", lambda d: d.back_last.eq("Carbon"), lambda d: d.back_last.isin(["Au", "Ag"]), lambda d: d.lead_based),
    Rule("R10", "PTAA or NiOx HTL > PEDOT:PSS (p-i-n)", lambda d: d.htl1.str.contains("PTAA|NiO"), lambda d: d.htl1.eq("PEDOT:PSS"),
         lambda d: d.Cell_architecture.astype(str).eq("pin")),
    Rule("R11", "BCP interlayer > none (p-i-n)", lambda d: d.etl_seq.str.contains("BCP"), lambda d: ~d.etl_seq.str.contains("BCP"),
         lambda d: d.Cell_architecture.astype(str).eq("pin")),
    Rule("R12", "DMF:DMSO precursor > DMF only", lambda d: d.solvent.eq("DMF; DMSO"), lambda d: d.solvent.eq("DMF"), lambda d: d.lead_based),
    Rule("R13", "Chlorobenzene antisolvent > other antisolvents", lambda d: d.quench.eq("Chlorobenzene"),
         lambda d: d.quench.isin(["Toluene", "Diethyl ether", "Ethyl acetate", "Anisole", "Trifluorotoluene"]), lambda d: d.lead_based),
    Rule("R14", "n-i-p > p-i-n under humidity (RH>=30%)", lambda d: d.Cell_architecture.astype(str).eq("nip"),
         lambda d: d.Cell_architecture.astype(str).eq("pin"), lambda d: d.lead_based & (d.rh_test >= 30)),
    Rule("R15", "Encapsulated > unencapsulated", lambda d: d.encap.eq("True"), lambda d: d.encap.eq("False"), lambda d: d.lead_based,
         match_encapsulation=False),
]


def _covariates(d: pd.DataFrame, drop_enc: bool) -> np.ndarray:
    def lump(c):
        v = d[c].astype(str)
        return v.where(v.map(v.value_counts()) >= 30, "other")
    C = pd.DataFrame({"p": lump("protocol"), "atm": lump("atm"), "bias": lump("bias"),
                      "Tb": pd.cut(d.temp, [-1, 30, 50, 70, 200]).astype(str),
                      "Lb": pd.cut(d.light, [-1, 0.01, 50, 2000]).astype(str),
                      "Hb": pd.cut(d.rh, [-1, 5, 40, 101]).astype(str)})
    if not drop_enc:
        C["enc"] = d.encap.astype(str)
    X = pd.get_dummies(C, drop_first=True).astype(float)
    X["logt"] = np.log10(d.t_h)
    return X.to_numpy()


def _boot(groups, fn, B, rng):
    ug = np.unique(groups)
    idx = {g: np.where(groups == g)[0] for g in ug}
    vals = np.array([fn(np.concatenate([idx[g] for g in rng.choice(ug, len(ug))])) for _ in range(B)])
    vals = vals[np.isfinite(vals)]
    return [float(np.percentile(vals, 2.5)), float(np.percentile(vals, 97.5))]


def evaluate_rule(df: pd.DataFrame, a_mask, b_mask, label: str = "y_extrap", claimed: int = +1,
              match_encapsulation: bool = True, min_papers: int = 5, B: int = 1000, seed: int = 0) -> dict:
    """Evaluate one contrast. ``a_mask``/``b_mask`` are boolean arrays aligned with ``df`` (overlap goes to A)."""
    rng = np.random.default_rng(seed)
    a_mask = np.asarray(a_mask, bool)
    b_mask = np.asarray(b_mask, bool) & ~a_mask
    sel = (a_mask | b_mask) & np.isfinite(df[label].to_numpy())
    d = df[sel].reset_index(drop=True)
    a = a_mask[sel]
    y = d[label].to_numpy()
    g = d.doi.astype(str).to_numpy()
    res = {"n_a": int(a.sum()), "n_b": int((~a).sum()), "papers": int(len(np.unique(g)))}
    if a.sum() == 0 or (~a).sum() == 0:
        res["verdict"] = "untestable"
        return res

    naive = lambda ii: y[ii][a[ii]].mean() - y[ii][~a[ii]].mean()  # noqa: E731
    res["naive"] = {"est": float(naive(np.arange(len(y)))), "ci": _boot(g, naive, B, rng)}

    X = np.c_[np.ones(len(y)), a.astype(float), _covariates(d, drop_enc=not match_encapsulation)]
    keep = X.std(0) > 0
    keep[:2] = True
    X = X[:, keep]
    adj = lambda ii: np.linalg.lstsq(X[ii], y[ii], rcond=None)[0][1]  # noqa: E731
    res["adjusted"] = {"est": float(adj(np.arange(len(y)))), "ci": _boot(g, adj, B, rng)}

    cell = d.cell if match_encapsulation else d.cell.str.replace(r"#(True|False)#", "#X#", regex=True)
    w = pd.DataFrame({"y": y, "a": a, "cell": cell.to_numpy(), "doi": g, "pce": d.pce.to_numpy()})
    w = w.groupby("cell").filter(lambda q: q.a.any() and (~q.a).any())
    within = {"papers": int(w.doi.nunique()) if len(w) else 0}
    if within["papers"] >= 1:
        ce = w.groupby(["doi", "cell"]).apply(lambda q: pd.Series({
            "e": q.y[q.a].mean() - q.y[~q.a].mean(), "dpce": q.pce[q.a].mean() - q.pce[~q.a].mean()})).reset_index()
        pe = ce.groupby("doi").agg(e=("e", "mean"), dpce=("dpce", "mean"))
        e = pe.e.to_numpy()
        within.update({"est": float(e.mean()), "pos": int((e > 0).sum()), "neg": int((e < 0).sum()),
                       "paper_effects": e.tolist(), "paper_dpce": pe.dpce.tolist()})
        if len(e) >= 3:
            bs = [rng.choice(e, len(e)).mean() for _ in range(B)]
            within["ci"] = [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))]
            within["sd_between_papers"] = float(e.std(ddof=1))
            n = within["pos"] + within["neg"]
            within["sign_test_p"] = float(binomtest(within["pos"], n).pvalue) if n else None
    res["within"] = within

    if within["papers"] < min_papers or "ci" not in within:
        res["verdict"] = "untestable"
    else:
        lo, hi = within["ci"]
        if (claimed > 0 and lo > 0) or (claimed < 0 and hi < 0):
            res["verdict"] = "replicated"
        elif (claimed > 0 and hi < 0) or (claimed < 0 and lo > 0):
            res["verdict"] = "reversed"
        else:
            res["verdict"] = "not resolved"
    return res


def run_registry(df: pd.DataFrame, rules=None, **kw) -> list[dict]:
    """Run the built-in rule registry (or a custom list of Rule objects) on a table from ``load_perovskite_db``."""
    d = add_descriptors(df)
    out = []
    for r in rules or REGISTRY:
        sc = np.asarray(r.scope(d), bool)
        res = evaluate_rule(d, np.asarray(r.a(d), bool) & sc, np.asarray(r.b(d), bool) & sc,
                        match_encapsulation=r.match_encapsulation, **kw)
        res.update({"id": r.id, "rule": r.statement})
        out.append(res)
    return out
