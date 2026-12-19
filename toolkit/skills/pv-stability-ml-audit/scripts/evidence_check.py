#!/usr/bin/env python3
"""Quick statistical checks for stability claims (standard library only).

Examples
  evidence_check.py --devices 3 --claimed-gain 1.8        # side-by-side comparison with 3 devices per arm
  evidence_check.py --literature-gain 5                   # own device vs a value reported by another lab
  evidence_check.py --gain 2                              # sample sizes needed for a 2x claim
  evidence_check.py --devices 6 --claimed-gain 2 --sd-within 0.15   # use the paper's own replicate spread (log10)
  evidence_check.py --n-a 27 --n-b 3 --claimed-gain 1.3 --cv 0.35     # unequal arms, spread from mean +- SD

The defaults describe DEVICE T80. For film/proxy studies always pass the paper's own spread (--cv or --sd-within).

Variance components (log10 lifetime) default to Perovskite Database medians: device-to-device 0.22,
lab-by-treatment 0.37, between-lab 0.47 decades.
"""
import argparse
import json
import math
from statistics import NormalDist

N = NormalDist()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--devices", type=int, help="devices per arm in a side-by-side comparison (equal arms)")
    ap.add_argument("--n-a", type=int, help="devices in arm A (unequal arms)")
    ap.add_argument("--n-b", type=int, help="devices in arm B (unequal arms)")
    ap.add_argument("--cv", type=float, help="paper's own coefficient of variation (SD/mean, linear units); converted to log10 SD assuming log-normal lifetimes")
    ap.add_argument("--claimed-gain", type=float, help="claimed lifetime gain (fold) of A over control")
    ap.add_argument("--literature-gain", type=float, help="claimed gain over a lifetime reported by another lab")
    ap.add_argument("--literature-records", type=int, default=1, help="number of independent literature values averaged")
    ap.add_argument("--gain", type=float, help="report sample sizes needed for this true gain")
    ap.add_argument("--sd-within", type=float, default=0.22)
    ap.add_argument("--tau", type=float, default=0.37)
    ap.add_argument("--sd-between", type=float, default=0.47)
    ap.add_argument("--alpha", type=float, default=0.05)
    ap.add_argument("--power", type=float, default=0.8)
    a = ap.parse_args()
    if a.cv is not None:
        a.sd_within = math.sqrt(math.log(1 + a.cv ** 2)) / math.log(10)
    if a.devices and not (a.n_a or a.n_b):
        a.n_a = a.n_b = a.devices
    z2 = N.inv_cdf(1 - a.alpha / 2)
    zp = z2 + N.inv_cdf(a.power)
    out = {"assumptions": {"sd_within": a.sd_within, "tau": a.tau, "sd_between": a.sd_between, "alpha": a.alpha, "power": a.power}}

    if a.n_a and a.n_b:
        se = a.sd_within * math.sqrt(1 / a.n_a + 1 / a.n_b)
        mdg = 10 ** (zp * se)
        r = {"n_a": a.n_a, "n_b": a.n_b, "sd_within_log10_used": round(a.sd_within, 3), "min_detectable_gain_80pct_power": round(mdg, 2),
             "significance_threshold_gain": round(10 ** (z2 * se), 2)}
        if min(a.n_a, a.n_b) == 1:
            r["note"] = "n=1 per arm: device-to-device spread cannot be separated from the effect; no statistical test possible."
        if a.claimed_gain:
            g = a.claimed_gain
            zstat = math.log10(g) / se
            r.update({"claimed_gain": g, "z": round(zstat, 2), "p_two_sided": round(2 * (1 - N.cdf(abs(zstat))), 4),
                      "verdict": ("supported" if g >= 10 ** (z2 * se) else "not distinguishable from device-to-device spread")
                      + (" (but underpowered: a true effect of this size is detected <80% of the time)" if g < mdg else "")})
        out["side_by_side"] = r

    if a.literature_gain:
        var = (a.sd_between ** 2 + a.sd_within ** 2) * (1 + 1 / a.literature_records)
        thr = 10 ** (z2 * math.sqrt(var))
        out["vs_literature"] = {"claimed_gain": a.literature_gain, "threshold_gain": round(thr, 1),
                                "verdict": "exceeds cross-lab noise" if a.literature_gain >= thr else
                                "within cross-lab noise: needs a side-by-side control"}

    if a.gain:
        d = math.log10(a.gain)
        out["sample_size"] = {"gain": a.gain, "devices_per_arm_one_lab": math.ceil(2 * (zp * a.sd_within / d) ** 2),
                              "labs_needed_6_devices_each": math.ceil(zp ** 2 * (a.tau ** 2 + 2 * a.sd_within ** 2 / 6) / d ** 2),
                              "p_opposite_sign_in_new_lab": round(N.cdf(-d / math.sqrt(a.tau ** 2 + 2 * a.sd_within ** 2 / 6)), 3)}
    if len(out) == 1:
        ap.print_help()
        return
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
