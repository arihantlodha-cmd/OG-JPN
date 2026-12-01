"""
Basic pension boost: align the two macroeconomic slides.

The replacement-rate adjustment differs by lifetime income group because the
basic pension (flat) and the earnings-related pension are trimmed at
different speeds: factor_j(t) = s_j B(t) + (1 - s_j) E(t), where s_j is the
basic share of group j's benefit and B, E follow the 2024 actuarial
valuation's "past 30 years" case (report chapter 4, pages 404-408).

Usage (from the repository root):
  export OGJPN_RUN_DIR=$HOME/ageing-lab/output/runs
  python scripts/pension_boost.py --shares     # print s_j, no solving
  python scripts/pension_boost.py              # current-rules base, aligned
Outputs go to $OGJPN_RUN_DIR/ogjpn_boost_{current,aligned}.
"""

import os
import sys

import numpy as np
from ogcore import utils

from ogjpn import pension_params
from ogjpn.constants import START_YEAR

_RUN = os.environ.get("OGJPN_RUN_DIR", "/tmp")
# Replacement rates, percent: (2024 level, final level, last year of the trim)
CURRENT = {"basic": (36.2, 25.5, 2057), "earnings": (25.0, 24.9, 2026)}
ALIGNED = {"basic": (36.2, 33.2, 2036), "earnings": (25.0, 22.9, 2036)}


def basic_shares(ss_dir):
    """Basic-pension share of each group's benefit in a solved baseline."""
    ss = utils.safe_read_pickle(os.path.join(ss_dir, "SS", "SS_vars.pkl"))
    p = utils.safe_read_pickle(os.path.join(ss_dir, "model_params.pkl"))
    monthly = (
        np.ravel(ss["theta"]) * ss["factor"] * np.ravel(ss["w"])[0]
    ) / (12.0 * p.S / 80.0)
    basic = pension_params.BASIC_PENSION_ANNUAL / 12
    return np.minimum(1.0, basic / monthly), monthly


def index_path(rule, years):
    """Benefit index (1 in 2024), linear to the final year, then flat."""
    start, end, last = rule
    return np.interp(years, [2024, last], [1.0, end / start])


def adjust_path(rules, shares, last_year=2058):
    """Factor by year (rows) and income group (columns)."""
    years = np.arange(START_YEAR, last_year + 1)
    basic = index_path(rules["basic"], years)[:, None]
    earnings = index_path(rules["earnings"], years)[:, None]
    return (basic * shares + earnings * (1.0 - shares)).tolist()


def breakeven_earnings(shares_rules=(CURRENT, ALIGNED)):
    """Annual earnings above which the long-run pension is lower when
    aligned (benefit formula: basic + earnings rate x annual earnings)."""
    cur, ali = shares_rules
    drop_e = cur["earnings"][1] / cur["earnings"][0]
    drop_e -= ali["earnings"][1] / ali["earnings"][0]
    gain_b = ali["basic"][1] / ali["basic"][0]
    gain_b -= cur["basic"][1] / cur["basic"][0]
    share = drop_e / (drop_e + gain_b)
    basic = pension_params.BASIC_PENSION_ANNUAL
    return basic * (1 - share) / share / pension_params.EARNINGS_RATE


def main():
    base = os.path.join(_RUN, "ogjpn_slide_base")
    shares, monthly = basic_shares(base)
    print("basic share by group:", np.round(shares, 3))
    print("monthly benefit by group, yen:", np.round(monthly, -2))
    cur = np.array(adjust_path(CURRENT, shares))[-1]
    ali = np.array(adjust_path(ALIGNED, shares))[-1]
    print("long-run factor, current:", np.round(cur, 3))
    print("long-run factor, aligned:", np.round(ali, 3))
    print("break-even annual earnings, yen:", round(breakeven_earnings(), -4))
    if "--shares" in sys.argv:
        return

    from dask.distributed import Client, LocalCluster
    from ogcore.parameters import Specifications

    from ogjpn import calibrate
    import slide_experiment as se

    cluster = LocalCluster(n_workers=2, threads_per_worker=1)
    client = Client(cluster)
    try:
        p0 = Specifications(baseline=True, num_workers=2)
        p0.update_specifications({"start_year": START_YEAR})
        calibrated = calibrate.Calibration(
            p0, use_demographics=True
        ).get_dict()
        base_dir = os.path.join(_RUN, "ogjpn_boost_current")
        if "--aligned-only" in sys.argv:
            from ogcore import utils as u

            from ogjpn import wealth

            p = u.safe_read_pickle(os.path.join(base_dir, "model_params.pkl"))
            ss = u.safe_read_pickle(os.path.join(base_dir, "SS", "SS_vars.pkl"))
            init = wealth.get_initial_hhwealth_dist(p, ss["b_sp1"]).tolist()
        else:
            init = se.solve(
                calibrated,
                {"replacement_rate_adjust": adjust_path(CURRENT, shares)},
                base_dir,
                client,
            )
            print("current rules solved", flush=True)
        se.solve(
            calibrated,
            {
                "replacement_rate_adjust": adjust_path(ALIGNED, shares),
                # keep the benefit formula of current rules, so that only the
                # slide differs (also for pensions already being paid)
                "baseline_theta": True,
            },
            os.path.join(_RUN, "ogjpn_boost_aligned"),
            client,
            base_dir,
            init_dist=init,
        )
        print("aligned solved", flush=True)
    finally:
        client.close()
        cluster.close()


if __name__ == "__main__":
    main()
