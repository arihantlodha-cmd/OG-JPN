"""
Steady-state sensitivity of OG-Japan's headline reform results.

For each uncertain parameter, move it to a low and a high value (one at a
time, everything else at the default calibration), re-solve the baseline
steady state and three headline reforms, and record the long-run percent
changes. The question is which conclusions keep their sign and rough size
across plausible parameter values.

Reforms are solved as OG-Core reforms (baseline=False, warm-started from
and scaled by the baseline). Levers are the same as examples/analysis_*.py:
  - pension age 65 -> 70           (retirement_age)
  - consumption tax 10% -> 12%     (tau_c)
  - pension replacement rate x0.9  (replacement_rate_adjust)

Usage:
  PYTHONPATH=~/OG-JPN python scripts/sensitivity_ss.py --out DIR [--only NAME]

Writes DIR/sensitivity_ss.csv (one row per parameter setting x reform) and
DIR/baseline_moments.csv (one row per parameter setting). Settings that do
not solve are recorded with status=failed rather than dropped.
"""

import argparse
import os
import shutil
import time
import traceback

import numpy as np
import pandas as pd
from ogcore import utils
from ogcore.execute import runner
from ogcore.parameters import Specifications

from ogjpn import calibrate
from ogjpn.constants import START_YEAR

J = 7  # OG-Core income groups (beta_annual is a length-J vector)

# name -> (parameter key, default value, low, high, how to set)
GRID = [
    ("beta_annual", 0.96, 0.94, 0.98),
    ("frisch", 0.4, 0.25, 0.6),
    ("sigma", 1.5, 1.25, 2.0),
    ("gamma", 0.43, 0.38, 0.48),
    ("g_y_annual", 0.008, 0.0, 0.015),
    ("delta_annual", 0.05, 0.04, 0.07),
    # Steady-state debt ratio. OG-Core allows debt_ratio_ss up to 5.0 (only
    # initial_debt_ratio is capped at 2.0), so test both sides of 2.0.
    ("debt_ratio_ss", 2.0, 1.5, 2.5),
    # Pension generosity in the baseline calibration (+/-10% on benefits);
    # the rr90 reform is then applied relative to this baseline level.
    ("replacement_rate_adjust", 1.0, 0.9, 1.1),
    # Foreign share of new government debt. Default 0.4 is OG-Core's; foreign
    # investors held about 12% of JGBs at end-2024 (MOF, from BOJ Flow of Funds).
    ("zeta_D", 0.4, 0.12, 0.25),
]

REFORMS = [
    ("age70", {"retirement_age": [70]}),
    ("ctax12", {"tau_c": [[0.12]]}),
    ("rr90", {"replacement_rate_adjust": [[0.9]]}),
]


def _scalar(x):
    return float(np.asarray(x).sum()) if np.ndim(x) else float(x)


def _param_value(key, value):
    if key == "beta_annual":
        return [value] * J
    if key == "gamma":
        return [value]
    if key == "zeta_D":
        return [value]
    if key == "replacement_rate_adjust":
        return [[value]]
    return value


def solve(calibrated, overrides, out_dir, baseline_dir=None):
    """Solve a steady state. With baseline_dir, solve as an OG-Core reform:
    the model-to-yen factor is held at the baseline value and the baseline
    solution is the starting guess (OG-Core's standard reform setup)."""
    is_base = baseline_dir is None
    p = Specifications(baseline=is_base, num_workers=1)
    p.update_specifications({"start_year": START_YEAR})
    scenario = dict(calibrated)
    scenario.update(overrides)
    calibrate.update_specs(p, scenario)
    p.output_base = out_dir
    p.baseline_dir = out_dir if is_base else baseline_dir
    runner(p, time_path=False, client=None)
    return utils.safe_read_pickle(os.path.join(out_dir, "SS", "SS_vars.pkl"))


def moments(ss):
    Y = _scalar(ss["Y"])
    return {
        "Y": Y,
        "C": _scalar(ss["C"]),
        "K": _scalar(ss["K"]),
        "L": _scalar(ss["L"]),
        "r": _scalar(ss["r"]),
        "K_Y": _scalar(ss["K"]) / Y,
        "C_Y": _scalar(ss["C"]) / Y,
        "pension_Y": _scalar(ss["agg_pension_outlays"]) / Y,
        "revenue_Y": _scalar(ss["total_tax_revenue"]) / Y,
        "G_Y": _scalar(ss["G"]) / Y,
        "D_Y": _scalar(ss["D"]) / Y,
    }


def settings(only=None):
    out = [("default", None, None)]
    for key, _default, low, high in GRID:
        out.append((f"{key}_low", key, low))
        out.append((f"{key}_high", key, high))
    if only:
        out = [s for s in out if s[0] in only.split(",")]
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--scratch", default="/tmp/ogjpn_sens")
    ap.add_argument("--only", default=None)
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)

    p0 = Specifications(baseline=True, num_workers=1)
    p0.update_specifications({"start_year": START_YEAR})
    calibrated = calibrate.Calibration(p0, use_demographics=True).get_dict()
    base_tau_c = calibrated.get("tau_c")
    print(f"Calibrated. Default tau_c = {base_tau_c}", flush=True)

    res_path = os.path.join(args.out, "sensitivity_ss.csv")
    mom_path = os.path.join(args.out, "baseline_moments.csv")
    rows, mrows = [], []
    for name, key, value in settings(args.only):
        t0 = time.time()
        over = {} if key is None else {key: _param_value(key, value)}
        try:
            base = solve(calibrated, over, os.path.join(args.scratch, name, "base"))
            bm = moments(base)
            mrows.append(
                {"setting": name, "param": key, "value": value, "status": "ok", **bm}
            )
        except Exception as exc:  # noqa: BLE001
            traceback.print_exc()
            mrows.append(
                {
                    "setting": name,
                    "param": key,
                    "value": value,
                    "status": f"failed: {type(exc).__name__}",
                }
            )
            for rname, _ in REFORMS:
                rows.append(
                    {
                        "setting": name,
                        "param": key,
                        "value": value,
                        "reform": rname,
                        "status": "baseline failed",
                    }
                )
            continue
        base_dir = os.path.join(args.scratch, name, "base")
        for rname, rover in REFORMS:
            rover = dict(rover)
            if rname == "rr90" and key == "replacement_rate_adjust":
                rover["replacement_rate_adjust"] = [[0.9 * value]]
            try:
                ref = solve(
                    calibrated,
                    {**over, **rover},
                    os.path.join(args.scratch, name, rname),
                    baseline_dir=base_dir,
                )
                rm = moments(ref)
                row = {
                    "setting": name,
                    "param": key,
                    "value": value,
                    "reform": rname,
                    "status": "ok",
                }
                for v in ["Y", "C", "K", "L"]:
                    row[f"d{v}_pct"] = 100 * (rm[v] - bm[v]) / bm[v]
                for v in ["pension_Y", "revenue_Y", "G_Y", "r", "K_Y", "C_Y"]:
                    row[f"base_{v}"] = bm[v]
                    row[f"reform_{v}"] = rm[v]
                rows.append(row)
            except Exception as exc:  # noqa: BLE001
                traceback.print_exc()
                rows.append(
                    {
                        "setting": name,
                        "param": key,
                        "value": value,
                        "reform": rname,
                        "status": f"failed: {type(exc).__name__}",
                    }
                )
        shutil.rmtree(os.path.join(args.scratch, name), ignore_errors=True)
        pd.DataFrame(rows).to_csv(res_path, index=False)
        pd.DataFrame(mrows).to_csv(mom_path, index=False)
        print(f"[{name}] done in {time.time() - t0:.0f}s", flush=True)

    print(f"Wrote {res_path} and {mom_path}", flush=True)


if __name__ == "__main__":
    main()
