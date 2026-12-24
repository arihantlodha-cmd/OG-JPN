"""Tests for ogjpn.work_by_age (no network or model solve needed)."""

import numpy as np
import pytest
from ogcore.parameters import Specifications

from ogjpn import work_by_age
from ogjpn.calibrate import Calibration, update_specs

SETTINGS = ["default", "japan", "japan_shape"]


def test_targets():
    t = work_by_age.targets()
    assert t.shape == (40,)
    assert np.isclose(t[0], 74.9 / 83.9)
    assert np.isclose(t[-1], 12.6 / 83.9)
    assert (np.diff(t) <= 0).all()


@pytest.mark.parametrize("setting", SETTINGS)
def test_factors(setting):
    f = work_by_age.get_factors(setting)
    assert f.shape == (80,)
    assert (f[:40] == 1).all()
    assert np.isfinite(f).all() and (f > 0).all()
    # Work is too high at 75 and over with the default, so it is made costlier.
    assert (f[55:] > 1).all()


def test_bad_inputs():
    with pytest.raises(ValueError):
        work_by_age.get_factors("us")
    with pytest.raises(ValueError):
        work_by_age.get_chi_n(np.ones(40))
    with pytest.raises(ValueError):
        Calibration(Specifications(), use_demographics=False, old_age_work="us")


def by_age(p):
    # newer OG-Core versions also store chi_n by income group
    chi_n = np.asarray(p.chi_n)
    if chi_n.ndim == 3:
        assert np.all(chi_n == chi_n[:, :, :1])
        chi_n = chi_n[:, :, 0]
    return np.atleast_2d(chi_n)


def test_calibration_option():
    p = Specifications()
    before = by_age(p)[0].copy()
    off = Calibration(p, use_demographics=False).get_dict()
    assert "chi_n" not in off
    on = Calibration(p, use_demographics=False, old_age_work="japan")
    update_specs(p, on.get_dict())
    after = by_age(p)
    assert np.allclose(after[0], before * work_by_age.get_factors())
    assert np.allclose(after, after[0])
