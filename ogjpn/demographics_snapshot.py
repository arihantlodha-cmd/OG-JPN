"""
Saved copy of Japan's demographic parameters, for use without a network.

``data/demographics_2025.npz`` holds what OG-Core's ``get_pop_objs``
returned for Japan (E=20, S=80, T=320, start year 2025) on 24 December
2026. Every lifetime-income group has the same demographics per person, so
only one column is stored. It is used only when the download fails.

Source: United Nations, Department of Economic and Social Affairs,
Population Division, World Population Prospects, processed by
OG-Core.
"""

import os

import numpy as np

PATH = os.path.join(os.path.dirname(__file__), "data", "demographics_2025.npz")
BY_GROUP = ("omega", "omega_SS", "omega_S_preTP")  # population shares
PER_PERSON = ("rho", "rho_preTP", "imm_rates", "imm_rates_preTP")


def matches(p):
    """True if the saved copy fits the dimensions and start year of ``p``."""
    return (p.E, p.S, p.T, p.start_year) == (20, 80, 320, 2025)


def load(p):
    """
    Demographic parameters in the format of OG-Core's ``get_pop_objs``.

    Args:
        p (ogcore Specifications): supplies E, S, T, start_year and lambdas

    Returns:
        dict: parameters accepted by ``update_specifications``
    """
    if not matches(p):
        raise ValueError(
            "The saved demographics only fit E=20, S=80, T=320 and a 2025 "
            "start year. Other settings need the UN data download."
        )
    lambdas = np.asarray(p.lambdas, dtype=float).ravel()
    with np.load(PATH) as f:
        out = {k: f[k][..., None] * lambdas for k in BY_GROUP}
        out.update(
            {k: np.repeat(f[k][..., None], lambdas.size, -1) for k in PER_PERSON}
        )
        out["g_n"] = f["g_n"]
        out["g_n_ss"] = float(f["g_n_ss"])
        out["g_n_preTP"] = float(f["g_n_preTP"])
    return out
