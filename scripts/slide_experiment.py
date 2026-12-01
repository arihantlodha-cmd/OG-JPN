"""
Do the results survive a baseline with the macroeconomic slide?

The central baseline keeps the replacement rate fixed, so pension spending
rises with ageing. Japan trims benefits automatically (modified indexation).
This experiment approximates the trim as a uniform factor on every benefit,
falling linearly from 1 in 2025 to 50.4/61.2 in 2057 and constant after: the
2024 actuarial valuation's "past 30 years" case (replacement rate 61.2 to 50.4
percent, adjustment ending 2057). It is an approximation: the real slide falls
mainly on the basic pension, and applies year by year according to prices and
wages.

Solves a new baseline and, against it, pension age 70 (pensions in payment
protected), consumption tax 12 percent and a further 10 percent benefit cut,
under the default fiscal closure.

Usage:
  export OGJPN_RUN_DIR=$HOME/ageing-lab/output/runs
  export PYTHONPATH=$HOME/OG-Core-runs:$HOME/OG-JPN
  python scripts/slide_experiment.py
Outputs go to $OGJPN_RUN_DIR/ogjpn_slide_{base,age70,ctax12,rr90}.
"""

import os

import numpy as np
from dask.distributed import Client, LocalCluster
from ogcore import TPI, utils
from ogcore.execute import runner
from ogcore.parameters import Specifications

from ogjpn import calibrate, wealth
from ogjpn.constants import START_YEAR

TPI.ENFORCE_SOLUTION_CHECKS = False

_RUN = os.environ.get("OGJPN_RUN_DIR", "/tmp")
END_FACTOR = 50.4 / 61.2
END_YEAR = 2057


def slide_path(scale=1.0):
    """Adjustment factor by year (rows) for a single column, broadcast
    by OG-Core across income groups; the last row holds thereafter."""
    n = END_YEAR - START_YEAR + 1
    return (scale * np.linspace(1.0, END_FACTOR, n)).reshape(n, 1).tolist()


REFORMS = {
    "age70": {
        "retirement_age": [65],
        "pension_regimes": [
            {"year": START_YEAR, "max_age_at_start": 63, "retirement_age": 70}
        ],
    },
    "ctax12": {"tau_c": [[0.12]]},
    "rr90": {"replacement_rate_adjust": slide_path(0.9)},
}


def solve(calibrated, overrides, out, client, baseline_dir=None, init_dist=None):
    is_base = baseline_dir is None
    p = Specifications(baseline=is_base, num_workers=2)
    p.update_specifications({"start_year": START_YEAR})
    scenario = dict(calibrated)
    scenario["replacement_rate_adjust"] = slide_path()
    scenario.update(overrides)
    calibrate.update_specs(p, scenario)
    p.update_specifications({"TPI_outer_method": "anderson"})
    p.output_base = out
    p.baseline_dir = out if is_base else baseline_dir
    if init_dist is None:
        runner(p, time_path=False, client=client)
        ss = utils.safe_read_pickle(os.path.join(out, "SS", "SS_vars.pkl"))
        init_dist = wealth.get_initial_hhwealth_dist(p, ss["b_sp1"]).tolist()
    p.update_specifications({"initial_hhwealth_dist": init_dist})
    runner(p, time_path=True, client=client)
    return init_dist


def main():
    cluster = LocalCluster(n_workers=2, threads_per_worker=1)
    client = Client(cluster)
    try:
        p0 = Specifications(baseline=True, num_workers=2)
        p0.update_specifications({"start_year": START_YEAR})
        calibrated = calibrate.Calibration(p0, use_demographics=True).get_dict()
        base_dir = os.path.join(_RUN, "ogjpn_slide_base")
        init = solve(calibrated, {}, base_dir, client)
        print("slide baseline solved", flush=True)
        for name, over in REFORMS.items():
            solve(
                calibrated,
                over,
                os.path.join(_RUN, f"ogjpn_slide_{name}"),
                client,
                base_dir,
                init_dist=init,
            )
            print(f"slide {name} solved", flush=True)
    finally:
        client.close()
        cluster.close()


if __name__ == "__main__":
    main()
