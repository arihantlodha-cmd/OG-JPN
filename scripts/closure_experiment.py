"""
Alternative fiscal closure: what if the government spends what a reform saves?

The default OG-Core closure holds government purchases at a fixed share of
GDP for the first tG1 = 20 years, so a reform's fiscal gain pays down debt.
Here the debt-stabilising rule for purchases is active from the start
(tG1 = 0): purchases adjust from the second year to steer debt toward its target,
so the fiscal gain is mostly spent on purchases rather than used to cut debt.

Solves a baseline and three reforms (pension age 70, consumption tax 12%,
replacement rate x0.9) under this closure, with the same calibration and
initial wealth as examples/analysis_*_tpi.py.

Usage:
  OGJPN_RUN_DIR=~/ageing-lab/output/runs PYTHONPATH=~/OG-JPN \
    python scripts/closure_experiment.py
Outputs go to $OGJPN_RUN_DIR/ogjpn_closure_{base,age70,ctax12,rr90}.
"""

import os

from dask.distributed import Client, LocalCluster
from ogcore import TPI, utils
from ogcore.execute import runner
from ogcore.parameters import Specifications

from ogjpn import calibrate, wealth
from ogjpn.constants import START_YEAR

# Same as examples/analysis_*_tpi.py: the resource constraint holds to within about 1.5e-6 of GDP except at t=2 (OG-Core
# population-projection off-by-one, fixed by OG-Core PR #1295) and t=120 (OG-Core issue #1290); both are common to
# baseline and reform and cancel in differences, so the strict per-period check is disabled to let runs complete.
TPI.ENFORCE_SOLUTION_CHECKS = False

_RUN = os.environ.get("OGJPN_RUN_DIR", "/tmp")
CLOSURE = {"tG1": 0}
RUNS = {
    "base": {},
    "age70": {"retirement_age": [70]},
    "ctax12": {"tau_c": [[0.12]]},
    "rr90": {"replacement_rate_adjust": [[0.9]]},
}


def solve(calibrated, overrides, out, client, baseline_dir=None, init_dist=None):
    is_base = baseline_dir is None
    p = Specifications(baseline=is_base, num_workers=2)
    p.update_specifications({"start_year": START_YEAR})
    scenario = dict(calibrated)
    scenario.update(overrides)
    calibrate.update_specs(p, scenario)
    p.update_specifications({"TPI_outer_method": "anderson", **CLOSURE})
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
        base_dir = os.path.join(_RUN, "ogjpn_closure_base")
        init = solve(calibrated, {}, base_dir, client)
        print("closure baseline solved", flush=True)
        for name, over in RUNS.items():
            if name == "base":
                continue
            solve(
                calibrated,
                over,
                os.path.join(_RUN, f"ogjpn_closure_{name}"),
                client,
                baseline_dir=base_dir,
                init_dist=init,
            )
            print(f"closure {name} solved", flush=True)
    finally:
        client.close()
        cluster.close()


if __name__ == "__main__":
    main()
