"""Sample-size rules for stability claims on log10-lifetime scale.

Default variance components are the medians estimated from the Perovskite Database v1.0.1:
  SD_WITHIN   0.22 decades  device-to-device spread of nominally identical devices aged together (x1.7)
  TAU         0.37 decades  lab-by-treatment heterogeneity of the same contrast across papers (x2.4)
  SD_BETWEEN  0.47 decades  spread of the same nominal device + protocol between papers (x3.0)
Replace them with your own estimates when you have replicate data.
"""
from __future__ import annotations

import math

from scipy.stats import norm

SD_WITHIN = 0.22
TAU = 0.37
SD_BETWEEN = 0.47


def _z(alpha, power):
    return norm.ppf(1 - alpha / 2) + norm.ppf(power)


def devices_per_arm(gain: float, sd_within: float = SD_WITHIN, alpha: float = 0.05, power: float = 0.8) -> int:
    """Devices per arm to detect a true ``gain``-fold lifetime change in a side-by-side, single-lab comparison."""
    d = math.log10(gain)
    return math.ceil(2 * (_z(alpha, power) * sd_within / d) ** 2)


def labs_needed(gain: float, devices: int = 6, tau: float = TAU, sd_within: float = SD_WITHIN,
                alpha: float = 0.05, power: float = 0.8) -> int:
    """Independent laboratories (each running ``devices`` per arm) needed to show the mean gain across labs."""
    d = math.log10(gain)
    return math.ceil(_z(alpha, power) ** 2 * (tau ** 2 + 2 * sd_within ** 2 / devices) / d ** 2)


def p_opposite_sign(gain: float, devices: int = 6, tau: float = TAU, sd_within: float = SD_WITHIN) -> float:
    """Probability that a new laboratory observes the opposite sign for a real ``gain``-fold effect."""
    d = math.log10(gain)
    return float(norm.cdf(-d / math.sqrt(tau ** 2 + 2 * sd_within ** 2 / devices)))


def cross_lab_threshold(sd_between: float = SD_BETWEEN, sd_within: float = SD_WITHIN, alpha: float = 0.05,
                        n_records: int = 1) -> float:
    """Fold difference a single device must show over a literature value from another lab to exceed lab noise.

    ``n_records``: number of independent literature records (different papers) averaged as the reference.
    """
    var = (sd_between ** 2 + sd_within ** 2) * (1 + 1 / n_records)
    return float(10 ** (norm.ppf(1 - alpha / 2) * math.sqrt(var)))


def min_detectable_gain(devices: int, sd_within: float = SD_WITHIN, alpha: float = 0.05, power: float = 0.8) -> float:
    """Smallest fold change a single-lab comparison with ``devices`` per arm can detect."""
    return float(10 ** (_z(alpha, power) * sd_within * math.sqrt(2 / devices)))


def summary(gain: float = 2.0, devices: int | None = None) -> dict:
    out = {"gain": gain, "devices_per_arm": devices_per_arm(gain), "labs_needed_6_devices": labs_needed(gain),
           "p_opposite_sign_new_lab": round(p_opposite_sign(gain), 3), "cross_lab_threshold_fold": round(cross_lab_threshold(), 1),
           "assumptions": {"sd_within": SD_WITHIN, "tau": TAU, "sd_between": SD_BETWEEN, "alpha": 0.05, "power": 0.8}}
    if devices:
        out["min_detectable_gain_with_your_n"] = round(min_detectable_gain(devices), 2)
    return out
