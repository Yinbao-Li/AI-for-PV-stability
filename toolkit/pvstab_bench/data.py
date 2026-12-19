"""Load the Perovskite Database and build a standardised stability table.

The database (Jacobsson et al., Nat. Energy 7, 107-115, 2022; CC BY 4.0) is not redistributed here.
Download ``Perovskite_database_content_all_data.csv`` (snapshot v1.0.1) yourself, see README.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

DB_INFO = {
    "name": "The Perovskite Database Project, snapshot v1.0.1",
    "citation": "T. J. Jacobsson et al., Nature Energy 7, 107-115 (2022), doi:10.1038/s41560-021-00941-3",
    "license": "CC BY 4.0",
    "file": "Perovskite_database_content_all_data.csv",
    "repository": "https://github.com/Jesperkemist/perovskitedatabase_data (tag v1.0.1, data/Perovskite_database_content_all_data.csv)",
}

PROTOCOL_FEATURES = ["protocol", "temp", "light", "bias", "rh", "atm", "encap"]
MATERIAL_FEATURES = ["arch", "comp", "dim2d", "cap2d", "gap", "add", "etl", "htl", "back", "dep", "pce", "year"]


def _num(x):
    try:
        return float(str(x).split(";")[0].split("|")[0].strip())
    except Exception:
        return np.nan


def _top(v: pd.Series, k: int) -> pd.Series:
    v = v.astype(str).str.strip()
    keep = v.value_counts().index[:k]
    return v.where(v.isin(keep), "other")


def load_perovskite_db(path: str) -> pd.DataFrame:
    """Return one row per device with a usable stability record.

    Columns
    -------
    y_extrap   log10 of the linearly extrapolated T80 (h) from end-of-test retention and test time
    censored   True when retention >= 99 % (extrapolated T80 is a lower bound)
    y_t80      log10 of the reported T80 (h), NaN when not reported
    t_h, retention, doi, composition, year, cell (paper x identical-protocol key)
    plus the feature columns listed in PROTOCOL_FEATURES and MATERIAL_FEATURES.
    """
    df = pd.read_csv(path, low_memory=False)
    s = df[df.Stability_measured == True].copy()  # noqa: E712
    s["t_h"] = pd.to_numeric(s.Stability_time_total_exposure, errors="coerce")
    s["retention"] = pd.to_numeric(s.Stability_PCE_end_of_experiment, errors="coerce")
    s = s[(s.t_h > 0) & (s.retention > 0) & (s.retention <= 120)].copy()
    rc = s.retention.clip(upper=99.0)
    s["y_extrap"] = np.log10(s.t_h * 20.0 / (100.0 - rc))
    s["censored"] = s.retention >= 99
    t80 = pd.to_numeric(s.Stability_PCE_T80, errors="coerce")
    s["y_t80"] = np.where(t80 > 0, np.log10(t80.where(t80 > 0)), np.nan)
    s["year"] = pd.to_datetime(s.Ref_publication_date, errors="coerce").dt.year
    s["doi"] = s.Ref_DOI_number.astype(str)
    s["composition"] = s.Perovskite_composition_long_form.astype(str)

    s["protocol"] = _top(s.Stability_protocol, 15)
    s["temp"] = s.Stability_temperature_range.map(_num)
    s["light"] = pd.to_numeric(s.Stability_light_intensity, errors="coerce")
    s["bias"] = _top(s.Stability_potential_bias_load_condition, 5)
    s["rh"] = pd.to_numeric(s.Stability_relative_humidity_average_value, errors="coerce")
    s["atm"] = _top(s.Stability_atmosphere, 8)
    s["encap"] = s.Encapsulation.astype(str)

    s["arch"] = _top(s.Cell_architecture, 4)
    s["comp"] = _top(s.Perovskite_composition_short_form, 30)
    s["dim2d"] = s.Perovskite_dimension_2D.astype(str)
    s["cap2d"] = s.Perovskite_dimension_3D_with_2D_capping_layer.astype(str)
    s["gap"] = pd.to_numeric(s.Perovskite_band_gap, errors="coerce")
    s["add"] = _top(s.Perovskite_additives_compounds, 30)
    s["etl"] = _top(s.ETL_stack_sequence, 30)
    s["htl"] = _top(s.HTL_stack_sequence, 30)
    s["back"] = _top(s.Backcontact_stack_sequence, 10)
    s["dep"] = _top(s.Perovskite_deposition_procedure, 15)
    s["pce"] = pd.to_numeric(s.JV_default_PCE, errors="coerce")

    # identical-test key within a paper: used for matched within-paper contrasts
    first = lambda x: str(x).split(";")[0].split("|")[0].strip()  # noqa: E731
    parts = [s.doi, s.Stability_protocol.astype(str), s.Stability_temperature_range.map(first),
             s.light.astype(str), s.Stability_relative_humidity_average_value.map(first),
             s.Stability_atmosphere.astype(str), s.encap, s.Stability_potential_bias_load_condition.astype(str),
             s.t_h.astype(str)]
    s["cell"] = parts[0].str.cat(parts[1:], sep="#")
    s.attrs["source"] = DB_INFO
    return s.reset_index(drop=True)


def encode(X: pd.DataFrame):
    """Integer-code object columns for HistGradientBoosting; return (array, categorical mask)."""
    X = X.copy()
    cat = []
    for c in X.columns:
        if X[c].dtype == object:
            X[c] = X[c].astype("category").cat.codes.astype(float)
            cat.append(True)
        else:
            cat.append(False)
    return X.values.astype(float), np.array(cat)
