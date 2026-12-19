"""
Phased increases in the pension age, written by birth year.

``phase_in()`` turns a schedule such as "one more year for every two birth
years, starting with people born in 1962" into OG-Core's ``pension_regimes``.
People born before the first birth year keep the current age, so pensions
already in payment are not stopped::

    scenario["retirement_age"] = [65]
    scenario["pension_regimes"] = phase_in(final_age=70, birth_years_per_step=2)

``birth_years_per_step=0`` raises the age to ``final_age`` at once.
"""

from ogjpn.constants import START_YEAR

CURRENT_AGE = 65
FIRST_BIRTH_YEAR = 1962


def phase_in(
    final_age=70,
    birth_years_per_step=2,
    first_birth_year=FIRST_BIRTH_YEAR,
    current_age=CURRENT_AGE,
):
    """Return the ``pension_regimes`` list for a phased pension age.

    OG-Core applies the list in order and later entries replace earlier ones,
    so each entry raises the age by a year for a younger set of birth years.
    """
    if final_age <= current_age:
        raise ValueError("final_age must be above current_age")
    if birth_years_per_step < 0:
        raise ValueError("birth_years_per_step can't be negative")
    oldest = START_YEAR - first_birth_year
    if birth_years_per_step == 0:
        steps = [(oldest, final_age)]
    else:
        steps = [
            (oldest - birth_years_per_step * i, current_age + 1 + i)
            for i in range(final_age - current_age)
        ]
    if steps[-1][0] < 0:
        raise ValueError(
            "the schedule must reach final_age for people alive in the first year"
        )
    return [
        {"year": START_YEAR, "max_age_at_start": age, "retirement_age": pension_age}
        for age, pension_age in steps
    ]


def pension_age_for(birth_year, final_age=70, birth_years_per_step=2):
    """Pension age of one birth year under the default first birth year."""
    late = birth_year - FIRST_BIRTH_YEAR
    if late < 0:
        return CURRENT_AGE
    if birth_years_per_step == 0:
        return final_age
    return min(final_age, CURRENT_AGE + 1 + late // birth_years_per_step)
