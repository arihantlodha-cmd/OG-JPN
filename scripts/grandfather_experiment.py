"""
Pension-age reforms that leave pensions already in payment alone.

Setting ``retirement_age`` to 68 or 70 outright also stops the pensions of
people under the new age who are already drawing one in 2025. Here the base
pension age stays 65 and a cohort regime applies the new age only to cohorts
that have not started drawing: model age index 43 and below in 2025
(``max_age_at_start`` = 63 in OG-Core's numbering, where the baseline first pays
at index 44). Reuses the saved baselines and their initial wealth.

In OG-Core's US-style formula each benefit is theta_j times the current wage,
with theta_j computed from the scenario's own steady-state earnings, so a later
pension age also changes the pensions of people already retired. With
``--hold-theta`` the age-70 reform is solved again with
``replacement_rate_adjust`` = baseline theta / reform theta, which keeps the
benefit factor at its baseline level (output ogjpn_ra_tpi_70_gf_theta).

Usage:
  OGJPN_RUN_DIR=~/ageing-lab/output/runs PYTHONPATH=~/OG-Core-runs:~/OG-JPN \
    python scripts/grandfather_experiment.py
Outputs go to $OGJPN_RUN_DIR/{ogjpn_ra_tpi_68_gf,ogjpn_ra_tpi_70_gf,
ogjpn_closure_age70_gf}.
"""

import os
import sys

import numpy as np
from closure_experiment import CLOSURE
from dask.distributed import Client, LocalCluster
from ogcore import TPI, utils
from ogcore.execute import runner
from ogcore.parameters import Specifications

from ogjpn import calibrate
from ogjpn.constants import START_YEAR

TPI.ENFORCE_SOLUTION_CHECKS = False

_RUN = os.environ.get("OGJPN_RUN_DIR", "/tmp")
# (output name, baseline name, new pension age, extra parameters)
RUNS = [
    ("ogjpn_ra_tpi_70_gf", "ogjpn_ra_tpi_65", 70, {}),
    ("ogjpn_closure_age70_gf", "ogjpn_closure_base", 70, CLOSURE),
    ("ogjpn_ra_tpi_68_gf", "ogjpn_ra_tpi_65", 68, {}),
]
MAX_AGE_AT_START = 63


def main():
    cluster = LocalCluster(n_workers=2, threads_per_worker=1)
    client = Client(cluster)
    try:
        p0 = Specifications(baseline=True, num_workers=2)
        p0.update_specifications({"start_year": START_YEAR})
        calibrated = calibrate.Calibration(p0, use_demographics=True).get_dict()
        runs = RUNS
        if "--hold-theta" in sys.argv:
            theta = {
                d: np.ravel(
                    utils.safe_read_pickle(os.path.join(_RUN, d, "SS", "SS_vars.pkl"))[
                        "theta"
                    ]
                )
                for d in ("ogjpn_ra_tpi_65", "ogjpn_ra_tpi_70")
            }
            factor = (theta["ogjpn_ra_tpi_65"] / theta["ogjpn_ra_tpi_70"]).tolist()
            print("replacement_rate_adjust", factor, flush=True)
            runs = [
                (
                    "ogjpn_ra_tpi_70_gf_theta",
                    "ogjpn_ra_tpi_65",
                    70,
                    {"replacement_rate_adjust": [factor]},
                )
            ]
        for name, base, age, extra in runs:
            base_dir = os.path.join(_RUN, base)
            base_p = utils.safe_read_pickle(os.path.join(base_dir, "model_params.pkl"))
            p = Specifications(baseline=False, num_workers=2)
            p.update_specifications({"start_year": START_YEAR})
            scenario = dict(calibrated)
            scenario["retirement_age"] = [65]
            scenario["pension_regimes"] = [
                {
                    "year": START_YEAR,
                    "max_age_at_start": MAX_AGE_AT_START,
                    "retirement_age": age,
                }
            ]
            calibrate.update_specs(p, scenario)
            p.update_specifications({"TPI_outer_method": "anderson", **extra})
            p.update_specifications(
                {"initial_hhwealth_dist": base_p.initial_hhwealth_dist.tolist()}
            )
            p.output_base = os.path.join(_RUN, name)
            p.baseline_dir = base_dir
            runner(p, time_path=True, client=client)
            print(f"{name} solved", flush=True)
    finally:
        client.close()
        cluster.close()


if __name__ == "__main__":
    main()
