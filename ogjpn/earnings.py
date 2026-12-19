"""
Earnings profiles for the seven lifetime-income groups, from Japanese data.

OG-Core's default ability matrix ``e`` is estimated on US tax data. This
module keeps its groups but replaces two features with Japanese ones:

* **Age shape (data).** Mean scheduled monthly pay of full-time workers by
  five-year age band, Basic Survey on Wage Structure 2025 (賃金構造基本統計
  調査), Ministry of Health, Labour and Welfare, table 2, both sexes. Values
  sit at band midpoints with monotone interpolation between them, and are
  flat below the first midpoint. No band is published after 65 to 69, so
  beyond 67 each group follows OG-Core's proportional change.
* **Spread (data).** Log distances from the age mean are multiplied by one
  number so that the Gini coefficient of the profiles at ages 20 to 64
  equals that of scheduled pay across all full-time workers in the same
  survey (appendix table 3). ``spread="default"`` skips this step.

The population-weighted mean of ``e`` is unchanged, so units are comparable.

Known limits, stated rather than hidden:

* Full-time employees only. Bonuses, part-time workers and the self-employed
  are left out, so the spread is probably too small. Running both values of
  ``spread`` brackets this.
* One cross-section, used as a lifetime profile that does not change.
* The seven groups are OG-Core's. Japan publishes no lifetime-income groups.
"""

import os

import numpy as np
import pandas as pd
from scipy.interpolate import PchipInterpolator
from scipy.optimize import brentq

_DATA = os.path.join(os.path.dirname(os.path.realpath(__file__)), "data")
MEAN_PAY = 340.6  # thousand yen a month, all full-time workers, 2025
WORKING_AGES = (20, 64)


def gini(x, weights):
    """Gini coefficient of values ``x`` with the given weights."""
    order = np.argsort(x)
    x, w = np.asarray(x)[order], np.asarray(weights)[order]
    w = w / w.sum()
    lorenz = np.concatenate([[0.0], np.cumsum(x * w) / (x * w).sum()])
    return float(1 - ((lorenz[1:] + lorenz[:-1]) * w).sum())


def survey_gini():
    """Gini of scheduled pay across full-time workers, from pay bands.

    Bands are placed at their midpoints. The open top band is set so that
    the published mean is matched.
    """
    d = pd.read_csv(os.path.join(_DATA, "wages_2025_distribution.csv"))
    low = d.band_low_thousand_yen.to_numpy()
    w = d.share_percent.to_numpy() / d.share_percent.sum()
    mid = (low[:-1] + low[1:]) / 2
    top = max((MEAN_PAY - (mid * w[:-1]).sum()) / w[-1], low[-1])
    return gini(np.append(mid, top), w)


def pay_by_age(ages):
    """Mean pay at each age relative to the all-age mean (flat after 67)."""
    d = pd.read_csv(os.path.join(_DATA, "wages_2025_by_age.csv"))
    mid = d.age_low.to_numpy() + 2.0
    f = PchipInterpolator(mid, d.scheduled_pay_thousand_yen.to_numpy())
    return f(np.clip(ages, mid[0], mid[-1])) / MEAN_PAY


def get_e(default_e, lambdas, omega_SS, starting_age=20, spread="japan"):
    """
    Build the S x J ability matrix.

    Args:
        default_e (array_like): OG-Core's ability matrix, S x J
        lambdas (array_like): group shares, length J
        omega_SS (array_like): steady-state population, length S or S x J
        starting_age (int): age of the first model period
        spread (str): "japan" or "default"

    Returns:
        ndarray: S x J ability matrix
    """
    if spread not in ("japan", "default"):
        raise ValueError("spread must be 'japan' or 'default'")
    base = np.asarray(default_e, float)
    lam = np.asarray(lambdas, float).ravel()
    pop = np.asarray(omega_SS, float)
    pop = pop.sum(axis=1) if pop.ndim == 2 else pop
    ages = starting_age + np.arange(base.shape[0])
    base_mean = base @ lam
    pay = pay_by_age(ages)
    last = int(np.where(ages == 67)[0][0])
    work = (ages >= WORKING_AGES[0]) & (ages <= WORKING_AGES[1])

    def build(k):
        rel = (base / base_mean[:, None]) ** k
        rel /= (rel @ lam)[:, None]
        e = pay[:, None] * rel
        e[last + 1 :] = e[last] * base[last + 1 :] / base[last]
        return e * (pop @ base_mean) / (pop @ (e @ lam))

    if spread == "default":
        return build(1.0)
    target = survey_gini()
    weights = (pop[work, None] * lam).ravel()
    return build(
        brentq(lambda k: gini(build(k)[work].ravel(), weights) - target, 0.05, 2.0)
    )
