"""
OG-Japan: what happens in the long run if Japan changes its pension age,
consumption tax or pension benefits? One command, about a minute.

    python examples/what_if.py --pension-age 70
    python examples/what_if.py --consumption-tax 12 --benefits 90
    python examples/what_if.py --pension-age 68 --earnings japan

Solves the current-policy steady state and the changed one, and prints the
difference. It compares two long-run steady states, so it says nothing about
the years in between or who gains during them (see the transition examples).
Read directions and rough sizes, not the last digit.
"""

import argparse
import os
import tempfile

import numpy as np
from ogcore import utils
from ogcore.execute import runner
from ogcore.parameters import Specifications

from ogjpn import calibrate
from ogjpn.constants import START_YEAR


def parse_args(argv=None):
    """Read and check the policy choices."""
    a = argparse.ArgumentParser(
        description="Long-run effect of a policy change in OG-Japan."
    )
    a.add_argument("--pension-age", type=int, help="now 65; 60 to 75")
    a.add_argument("--consumption-tax", type=float, help="percent, now 10; 0 to 30")
    a.add_argument("--benefits", type=float, help="percent of today's; 50 to 120")
    a.add_argument(
        "--earnings",
        choices=("default", "japan", "japan_shape"),
        default="default",
        help="earnings profiles, used on both sides (see ogjpn.earnings)",
    )
    a.add_argument(
        "--old-age-work",
        choices=("default", "japan"),
        default="default",
        help="work from age 60, used on both sides (see ogjpn.work_by_age)",
    )
    args = a.parse_args(argv)
    for name, low, high in (
        ("pension_age", 60, 75),
        ("consumption_tax", 0, 30),
        ("benefits", 50, 120),
    ):
        value = getattr(args, name)
        if value is not None and not low <= value <= high:
            a.error(f"--{name.replace('_', '-')} must be {low} to {high}")
    if args.pension_age is args.consumption_tax is args.benefits is None:
        a.error("choose at least one change, e.g. --pension-age 70")
    return args


def policy(args):
    """Turn the choices into OG-Core parameters."""
    out = {}
    if args.pension_age is not None:
        out["retirement_age"] = [args.pension_age]
    if args.consumption_tax is not None:
        out["tau_c"] = [[args.consumption_tax / 100]]
    if args.benefits is not None:
        out["replacement_rate_adjust"] = [[args.benefits / 100]]
    return out


def solve(calibrated, change, folder):
    """Solve one steady state and return its results."""
    p = Specifications(baseline=True, num_workers=1)
    p.update_specifications({"start_year": START_YEAR})
    calibrate.update_specs(p, {**calibrated, **change})
    p.baseline_dir = p.output_base = folder
    runner(p, time_path=False, client=None)
    return utils.safe_read_pickle(os.path.join(folder, "SS", "SS_vars.pkl"))


def table(base, reform):
    """Rows of (label, before, after, change, unit)."""

    def total(run, name):
        return float(np.sum(run[name]))

    rows = []
    for label, name in (
        ("Output", "Y"),
        ("Consumption", "C"),
        ("Capital", "K"),
        ("Hours worked (effective)", "L"),
    ):
        pct = 100 * (total(reform, name) / total(base, name) - 1)
        rows.append((label, None, None, pct, "%"))
    for label, name in (
        ("Pension bill, % of GDP", "agg_pension_outlays"),
        ("Tax revenue, % of GDP", "total_tax_revenue"),
    ):
        b, r = (100 * total(x, name) / total(x, "Y") for x in (base, reform))
        rows.append((label, b, r, r - b, "points"))
    return rows


def main(argv=None):
    args = parse_args(argv)
    p0 = Specifications(baseline=True, num_workers=1)
    p0.update_specifications({"start_year": START_YEAR})
    calibrated = calibrate.Calibration(
        p0,
        use_demographics=True,
        earnings_profiles=args.earnings,
        old_age_work=args.old_age_work,
    ).get_dict()
    with tempfile.TemporaryDirectory() as tmp:
        base = solve(calibrated, {}, os.path.join(tmp, "base"))
        reform = solve(calibrated, policy(args), os.path.join(tmp, "reform"))
    print("\nLong-run change from current policy")
    for label, before, after, change, unit in table(base, reform):
        levels = "" if before is None else f"  ({before:.1f} to {after:.1f})"
        print(f"  {label:<26}{change:+6.2f} {unit}{levels}")


if __name__ == "__main__":
    main()
