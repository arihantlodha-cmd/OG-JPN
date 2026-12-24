"""
Work in old age, matched to Japanese employment rates (option).

OG-Core's default disutility of work is a US calibration. With it, OG-Japan's
people aged 75 and over work 45 to 50 percent of the hours of people aged 55
to 59. Japan's 2025 Labour Force Survey has 12.6 percent of them
employed, against 83.9 percent at 55 to 59, a ratio of 0.15.

``get_chi_n()`` multiplies OG-Core's disutility of work by one factor per age
from 60. The factors are stored in ``data/work_by_age_factors.csv``. They were
fitted in the steady state, with each earnings option, until average hours
relative to ages 55 to 59 were within 1 percent of the employment rates
relative to ages 55 to 59.

Limits: employment rates ignore the shorter hours of older workers, so work in
old age is probably still too high. The factors differ by age, not by income
group. They fit this calibration, so a different one needs a new fit.
"""

import importlib.resources

import numpy as np
import pandas as pd

FIRST_AGE = 60
# Employment rates in percent, both sexes, 2025 averages: Statistics Bureau of
# Japan, Labour Force Survey. Keys are the first and last age of each band.
EMPLOYMENT_RATES = {
    (55, 59): 83.9,
    (60, 64): 74.9,
    (65, 69): 54.5,
    (70, 74): 36.2,
    (75, 99): 12.6,
}


def targets():
    """Hours relative to ages 55 to 59, by age from 60 to 99."""
    rates = {
        age: rate
        for (first, last), rate in EMPLOYMENT_RATES.items()
        for age in range(first, last + 1)
    }
    ages = range(FIRST_AGE, 100)
    return np.array([rates[a] for a in ages]) / rates[55]


def get_factors(earnings_profiles="default"):
    """Stored factors on the disutility of work for ages 20 to 99."""
    path = importlib.resources.files("ogjpn").joinpath(
        "data", "work_by_age_factors.csv"
    )
    with path.open("r") as f:
        table = pd.read_csv(f, index_col="age")
    if earnings_profiles not in table:
        raise ValueError(f"no factors for earnings '{earnings_profiles}'")
    return np.concatenate(
        [np.ones(FIRST_AGE - 20), table[earnings_profiles].to_numpy()]
    )


def get_chi_n(chi_n, earnings_profiles="default"):
    """
    Scale the disutility of work from age 60.

    Args:
        chi_n (array_like): disutility of work for the 80 ages 20 to 99
        earnings_profiles (str): the earnings option in use, as in
            ``ogjpn.calibrate.Calibration``

    Returns:
        Numpy array: the scaled disutility of work, length 80
    """
    chi_n = np.asarray(chi_n, dtype=float)
    if chi_n.shape != (80,):
        raise ValueError("the work-by-age factors need S=80 (ages 20 to 99)")
    return chi_n * get_factors(earnings_profiles)
