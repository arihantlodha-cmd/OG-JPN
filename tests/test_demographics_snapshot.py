"""Tests for the offline demographics (no network or model solve needed)."""

import numpy as np
import pytest
import requests
from ogcore import demographics
from ogcore.parameters import Specifications

from ogjpn import demographics_snapshot as snap
from ogjpn.calibrate import Calibration


@pytest.fixture()
def p():
    q = Specifications(baseline=True)
    q.update_specifications({"start_year": 2025})
    return q


def _no_network(*args, **kwargs):
    raise requests.exceptions.ConnectTimeout("no network")


def test_shapes_and_shares(p):
    d = snap.load(p)
    assert d["omega"].shape == (p.T + p.S, p.S, p.J)
    assert np.allclose(d["omega"].sum(axis=(1, 2)), 1.0)
    assert np.allclose(d["omega_SS"].sum(axis=0), p.lambdas.ravel())
    assert ((d["rho"] >= 0) & (d["rho"] <= 1)).all()
    assert np.allclose(d["rho"][:, -1], 1.0)


def test_stationary_at_the_end(p):
    """Survivors plus migrants reproduce the long-run population."""
    d = snap.load(p)
    w, rho, imm = d["omega_SS"], d["rho"][-1], d["imm_rates"][-1]
    ahead = w[:-1] * (1 - rho[:-1]) + imm[1:] * w[1:]
    assert np.allclose(ahead, w[1:] * (1 + d["g_n_ss"]), atol=1e-12)


def test_used_when_download_fails(p, monkeypatch):
    monkeypatch.setattr(demographics, "get_pop_objs", _no_network)
    with pytest.warns(UserWarning, match="saved copy"):
        c = Calibration(p, use_demographics=True).get_dict()
    assert np.array_equal(c["omega"], snap.load(p)["omega"])


def test_other_dimensions_still_raise(monkeypatch):
    monkeypatch.setattr(demographics, "get_pop_objs", _no_network)
    q = Specifications(baseline=True)
    q.update_specifications({"start_year": 2027})
    with pytest.raises(requests.exceptions.ConnectionError):
        Calibration(q, use_demographics=True)
    with pytest.raises(ValueError):
        snap.load(q)


def test_download_is_preferred(p, monkeypatch):
    monkeypatch.setattr(demographics, "get_pop_objs", lambda *a, **k: {"g_n_ss": 0.5})
    assert Calibration(p, use_demographics=True).demographic_params == {"g_n_ss": 0.5}
