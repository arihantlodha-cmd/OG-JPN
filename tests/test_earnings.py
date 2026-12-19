"""Tests for ogjpn.earnings (no network or model solve needed)."""

import numpy as np
import pytest
from ogcore.parameters import Specifications

from ogjpn import earnings


@pytest.fixture(scope="module")
def inputs():
    p = Specifications()
    pop = np.linspace(1.4, 0.2, p.S)
    return np.asarray(p.e)[0], p.lambdas.ravel(), pop / pop.sum()


@pytest.mark.parametrize("spread", ["japan", "default"])
def test_mean_kept_and_positive(inputs, spread):
    base, lam, pop = inputs
    e = earnings.get_e(base, lam, pop, spread=spread)
    assert e.shape == base.shape
    assert (e > 0).all()
    assert np.isclose(pop @ (e @ lam), pop @ (base @ lam))


def test_age_shape_matches_survey(inputs):
    base, lam, pop = inputs
    mean = earnings.get_e(base, lam, pop) @ lam
    # Ages 57 and 22 are band midpoints: 396.2 and 242.8 thousand yen.
    assert np.isclose(mean[57 - 20] / mean[22 - 20], 396.2 / 242.8)
    assert np.isclose(mean[67 - 20] / mean[57 - 20], 285.3 / 396.2)


def test_spread_matches_survey(inputs):
    base, lam, pop = inputs
    e = earnings.get_e(base, lam, pop)[:45]
    w = (pop[:45, None] * lam).ravel()
    assert np.isclose(earnings.gini(e.ravel(), w), earnings.survey_gini())
    assert np.isclose(earnings.survey_gini(), 0.230, atol=0.001)


def test_group_profiles_after_67_follow_default(inputs):
    base, lam, pop = inputs
    e = earnings.get_e(base, lam, pop)
    assert np.allclose(e[60] / e[47], base[60] / base[47])


def test_gini_known_values():
    assert np.isclose(earnings.gini([1, 1, 1], [1, 1, 1]), 0)
    assert np.isclose(earnings.gini([0, 1], [1, 1]), 0.5)


def test_bad_spread(inputs):
    with pytest.raises(ValueError):
        earnings.get_e(*inputs, spread="us")


def test_calibration_option_checks():
    from ogjpn.calibrate import Calibration

    p = Specifications()
    with pytest.raises(ValueError):
        Calibration(p, use_demographics=False, earnings_profiles="us")
    with pytest.raises(ValueError):
        Calibration(p, use_demographics=False, earnings_profiles="japan")
    d = Calibration(p, use_demographics=False).get_dict()
    assert "e" not in d
