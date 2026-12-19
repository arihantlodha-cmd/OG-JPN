"""Tests for the what_if example (no network or model solve)."""

import importlib.util
from pathlib import Path

import numpy as np
import pytest

_PATH = Path(__file__).resolve().parents[1] / "examples" / "what_if.py"
_SPEC = importlib.util.spec_from_file_location("what_if", _PATH)
what_if = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(what_if)


def test_policy_units():
    args = what_if.parse_args(
        ["--pension-age", "70", "--consumption-tax", "12", "--benefits", "90"]
    )
    assert what_if.policy(args) == {
        "retirement_age": [70],
        "tau_c": [[0.12]],
        "replacement_rate_adjust": [[0.9]],
    }


@pytest.mark.parametrize("argv", [[], ["--pension-age", "90"], ["--benefits", "0.9"]])
def test_bad_choices_stop(argv):
    with pytest.raises(SystemExit):
        what_if.parse_args(argv)


def test_table_changes():
    base = {"Y": 2.0, "C": 1.0, "K": 4.0, "L": 1.0}
    base["agg_pension_outlays"] = np.array([0.1, 0.1])
    base["total_tax_revenue"] = 0.6
    reform = {**base, "Y": 2.2}
    reform["agg_pension_outlays"] = np.array([0.11, 0.0])
    rows = {r[0]: r[3] for r in what_if.table(base, reform)}
    assert np.isclose(rows["Output"], 10.0)
    assert np.isclose(rows["Pension bill, % of GDP"], -5.0)
