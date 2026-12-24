"""
OG-Japan (OG-JPN) calibration.

The Calibration class assembles the country-specific pieces (macro
parameters, tax parameters, and demographics) into a single dict that can
be handed to an OG-Core Specifications object via
``update_specifications``. This mirrors the Calibration classes in the
other country models (OG-USA, OG-THA, OG-BRA).

Phase status:
  - macro parameters: provisional first pass (ogjpn.macro_params)
  - tax parameters: progressive labor income tax fitted to NTA data, an
    effective capital income tax from the national accounts, and payroll,
    corporate, and consumption taxes from published Japanese rates
    (ogjpn.tax_params)
  - demographics: live UN data by country code 392, requires a UN API
    token (see README); optional so the pipeline still runs without it
  - earnings: OG-Core's US-based profiles by default, or Japanese age shape
    and spread from the Basic Survey on Wage Structure (ogjpn.earnings)
  - work in old age: OG-Core's default disutility of work, or factors that
    match Japanese employment rates by age (ogjpn.work_by_age)
"""

import warnings

import numpy as np
import requests
from ogcore import demographics

from ogjpn import (
    demographics_snapshot,
    earnings,
    macro_params,
    pension_params,
    tax_params,
    work_by_age,
)
from ogjpn.constants import UN_COUNTRY_CODE

# Initial guess for OG-Core's model-to-currency factor when the model is
# anchored to yen: the steady-state factor is about 6.6 million yen per
# model unit. OG-Core validates initial_guess_factor_SS against a maximum
# of 500,000, set with dollar-anchored models in mind, and the steady state
# does not converge from a guess at that cap, so update_specs sets it
# directly on the Specifications object.
FACTOR_GUESS_JPY = 6.7e6
# Solver starting points for earnings_profiles="japan", from its solved steady
# state. The default guesses do not converge with these profiles. They affect
# only where the search starts: the solution is checked the same way.
JAPAN_EARNINGS_GUESSES = {
    "initial_guess_r_SS": 0.0414,
    "initial_guess_TR_SS": 0.0864,
    "initial_guess_factor_SS": 6288209.0,
}

_DIRECT_KEYS = ("initial_guess_factor_SS",)


def update_specs(p, params):
    """
    Apply a calibration dict to an OG-Core Specifications object.

    Use this instead of ``p.update_specifications(params)``: it passes
    everything through OG-Core's validation except the keys that must be
    set directly (the yen-scale ``initial_guess_factor_SS``).

    Args:
        p (ogcore Specifications): model parameters, updated in place
        params (dict): parameters, e.g. ``Calibration(p).get_dict()``
    """
    params = dict(params)
    direct = {k: params.pop(k) for k in _DIRECT_KEYS if k in params}
    p.update_specifications(params)
    for key, value in direct.items():
        setattr(p, key, value)


class Calibration:
    """OG-Japan calibration built on top of an OG-Core Specifications."""

    def __init__(
        self,
        p,
        use_demographics=True,
        demographic_data_path=None,
        income_tax="progressive",
        pension="japan",
        labor_share=None,
        earnings_profiles="default",
        old_age_work="default",
    ):
        """
        Args:
            p (ogcore Specifications): model parameters (supplies the E,
                S, T, and start_year dimensions)
            use_demographics (bool): whether to pull live Japan
                demographics (needs a UN API token); if False, only the
                macro and tax blocks are calibrated
            demographic_data_path (str): optional path to cache the
                downloaded demographic data
            income_tax (str): "progressive" (default; functions fitted to
                Japan's salary-bracket tax data) or "linear" (constant
                rates); see ogjpn.tax_params.get_tax_params
            pension (str): "japan" (default) for Japan's two-tier pension
                formula with the model anchored to yen
                (ogjpn.pension_params), or "us" for OG-Core's default US
                Social Security formula and dollar anchor
            labor_share (array_like): labor share of income by age for the
                progressive income tax; defaults to the stored steady-state
                shares (see scripts/calibrate_labor_share.py)
            earnings_profiles (str): "default" for OG-Core's US-based ability
                matrix, "japan" for Japanese age shape and spread, or
                "japan_shape" for the age shape only (ogjpn.earnings). The
                Japanese options need use_demographics=True
            old_age_work (str): "default" for OG-Core's disutility of work, or
                "japan" to match employment rates by age from 60 in the 2025
                Labour Force Survey (ogjpn.work_by_age)
        """
        if earnings_profiles not in ("default", "japan", "japan_shape"):
            raise ValueError(
                "earnings_profiles must be 'default', 'japan' or 'japan_shape'"
            )
        if earnings_profiles != "default" and not use_demographics:
            raise ValueError("Japanese earnings need use_demographics=True")
        if old_age_work not in ("default", "japan"):
            raise ValueError("old_age_work must be 'default' or 'japan'")
        self.macro_params = macro_params.get_macro_params(income_tax, pension)
        self.pension_params = {}
        mean_income = float(p.mean_income_data)
        if pension == "japan":
            self.pension_params = pension_params.get_pension_params()
            mean_income = self.pension_params["mean_income_data"]
            self.pension_params["initial_guess_factor_SS"] = FACTOR_GUESS_JPY
        elif pension != "us":
            raise ValueError("pension must be 'japan' or 'us'")
        # The income-tax functions are scaled to the income anchor in use.
        self.tax_params = tax_params.get_tax_params(
            p.S,
            income_tax=income_tax,
            mean_income=mean_income,
            labor_share=labor_share,
        )

        self.demographic_params = None
        if use_demographics:
            # Japan demographics from UN WPP data (country code 392): the UN
            # API with a token, otherwise OG-Core's offline mirror. Both need
            # a network, so a saved copy covers failed downloads.
            try:
                self.demographic_params = demographics.get_pop_objs(
                    p.E,
                    p.S,
                    p.T,
                    0,
                    99,
                    country_id=UN_COUNTRY_CODE,
                    initial_data_year=p.start_year - 1,
                    final_data_year=p.start_year + 1,
                    # income group shares (lambdas) so the demographic arrays
                    # come back J-wide and match the model's J income groups
                    income_percentiles=np.asarray(p.lambdas).ravel(),
                    GraphDiag=False,
                    download_path=demographic_data_path,
                )
            except (
                requests.exceptions.ConnectionError,
                requests.exceptions.Timeout,
            ):
                if not demographics_snapshot.matches(p):
                    raise
                warnings.warn(
                    "Could not download the UN population data. Using the "
                    "saved copy from December 2026 "
                    "(ogjpn/data/demographics_2025.npz).",
                    UserWarning,
                    stacklevel=2,
                )
                self.demographic_params = demographics_snapshot.load(p)

        self.earnings_params = {}
        if earnings_profiles != "default":
            self.earnings_params["e"] = earnings.get_e(
                np.asarray(p.e)[0],
                p.lambdas,
                self.demographic_params["omega_SS"],
                p.starting_age,
                spread="japan" if earnings_profiles == "japan" else "default",
            ).tolist()
        if earnings_profiles == "japan":
            self.earnings_params.update(JAPAN_EARNINGS_GUESSES)

        self.work_params = {}
        if old_age_work == "japan":
            # The default chi_n is the same in every period and, in OG-Core
            # versions that let it vary by income group, in every group.
            chi_n = np.asarray(p.chi_n)
            if chi_n.ndim == 3:
                chi_n = chi_n[:, :, 0]
            chi_n = np.atleast_2d(chi_n)[0]
            self.work_params["chi_n"] = work_by_age.get_chi_n(
                chi_n, earnings_profiles
            ).tolist()

    def get_dict(self):
        """
        Return the calibrated parameters as a dict. Apply it with
        ``ogjpn.calibrate.update_specs(p, d)``, which also handles the
        parameters OG-Core's validation would reject.
        """
        calibrated = {}
        calibrated.update(self.macro_params)
        calibrated.update(self.tax_params)
        calibrated.update(self.pension_params)
        calibrated.update(self.earnings_params)
        calibrated.update(self.work_params)
        if self.demographic_params is not None:
            # get_pop_objs returns exactly the demographic parameters that
            # update_specifications accepts, so pass them all through.
            calibrated.update(self.demographic_params)
        return calibrated
