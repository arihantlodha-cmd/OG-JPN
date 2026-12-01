"""
Pay for the aligned slides with a tax instead of debt and spending cuts.

Each year's extra pension spending (aligned minus current rules, from
pension_boost.py) is raised by changing one tax rate by
extra_t / base_t, where the base is aggregate consumption (consumption tax)
or the wage bill (labor tax, applied through the payroll rate), both from the
current-rules run. This is approximately, not exactly, budget neutral; the
debt path is compared afterwards.

Usage:  python scripts/pension_boost_financing.py [ctax] [wtax]
"""

import os
import sys

import numpy as np
from dask.distributed import Client, LocalCluster
from ogcore import utils
from ogcore.parameters import Specifications

import pension_boost as pb
import slide_experiment as se
from ogjpn import calibrate, wealth
from ogjpn.constants import START_YEAR

_RUN = os.environ.get("OGJPN_RUN_DIR", "/tmp")


def tax_overrides(kind, previous=None):
    def load(name, sub, f):
        return utils.safe_read_pickle(os.path.join(_RUN, name, sub, f))

    cur = load("ogjpn_boost_current", "TPI", "TPI_vars.pkl")
    ali = load("ogjpn_boost_aligned", "TPI", "TPI_vars.pkl")
    p = utils.safe_read_pickle(
        os.path.join(_RUN, "ogjpn_boost_current", "model_params.pkl")
    )
    n = p.T
    extra = np.ravel(ali["agg_pension_outlays"])[:n]
    extra = extra - np.ravel(cur["agg_pension_outlays"])[:n]
    if kind == "ctax":
        base, name, rate = np.ravel(cur["C"])[:n], "tau_c", p.tau_c
    else:
        base = (np.ravel(cur["w"]) * np.ravel(cur["L"]))[:n]
        name, rate = "tau_payroll", p.tau_payroll
    change = extra / base
    if previous:
        # second pass: add what the first pass failed to raise (or over-raised)
        run = load(previous, "TPI", "TPI_vars.pkl")
        prm = load(previous, "", "model_params.pkl")
        old = (getattr(prm, name) - rate)[:n, 0]
        spend = np.ravel(run["agg_pension_outlays"])[:n]
        spend = spend - np.ravel(cur["agg_pension_outlays"])[:n]
        raised = np.ravel(run["total_tax_revenue"])[:n]
        raised = raised - np.ravel(cur["total_tax_revenue"])[:n]
        change = old + (spend - raised) / base
    rows = rate.shape[0]
    change = np.concatenate([change, np.full(rows - n, change[-1])])
    print(kind, "rate change 2025/2045/2060/long run:",
          [round(float(change[i]), 4) for i in (0, 20, 35, n - 1)])
    return {name: (rate + change[:, None]).tolist()}


def main():
    kinds = [k for k in sys.argv[1:]] or ["ctax", "wtax"]
    base_dir = os.path.join(_RUN, "ogjpn_boost_current")
    shares, _ = pb.basic_shares(os.path.join(_RUN, "ogjpn_slide_base"))
    p = utils.safe_read_pickle(os.path.join(base_dir, "model_params.pkl"))
    ss = utils.safe_read_pickle(os.path.join(base_dir, "SS", "SS_vars.pkl"))
    init = wealth.get_initial_hhwealth_dist(p, ss["b_sp1"]).tolist()
    cluster = LocalCluster(n_workers=2, threads_per_worker=1)
    client = Client(cluster)
    try:
        p0 = Specifications(baseline=True, num_workers=2)
        p0.update_specifications({"start_year": START_YEAR})
        calibrated = calibrate.Calibration(
            p0, use_demographics=True
        ).get_dict()
        for kind in kinds:
            # "ctax2"/"wtax2" correct the first pass of "ctax"/"wtax"
            first = f"ogjpn_boost_{kind[:-1]}" if kind.endswith("2") else None
            over = tax_overrides(kind.rstrip("2"), first)
            over["baseline_theta"] = True
            over["replacement_rate_adjust"] = pb.adjust_path(pb.ALIGNED, shares)
            out = os.path.join(_RUN, f"ogjpn_boost_{kind}")
            se.solve(calibrated, over, out, client, base_dir, init_dist=init)
            print(kind, "solved", flush=True)
    finally:
        client.close()
        cluster.close()


if __name__ == "__main__":
    main()
