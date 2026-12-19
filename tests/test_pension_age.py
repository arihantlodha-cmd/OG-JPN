"""Phased pension ages, read back from the model's own arrays."""

import pytest
from ogcore.parameters import Specifications

from ogjpn.constants import START_YEAR
from ogjpn.pension_age import pension_age_for, phase_in


@pytest.mark.parametrize("step", [0, 2, 4])
def test_model_uses_the_schedule(step):
    p = Specifications(baseline=True, num_workers=1)
    p.update_specifications(
        {
            "start_year": START_YEAR,
            "retirement_age": [65],
            "pension_regimes": phase_in(birth_years_per_step=step),
        }
    )
    cells = [(0, s) for s in range(p.S)] + [(t, 0) for t in range(1, 60)]
    for t, s in cells:
        birth_year = START_YEAR + t - s - p.starting_age
        expected = pension_age_for(birth_year, birth_years_per_step=step)
        assert p.retire[t, s] == expected - p.starting_age - 1, birth_year


def test_known_birth_years():
    assert [pension_age_for(b) for b in (1961, 1962, 1963, 1964, 1970, 2000)] == [
        65,
        66,
        66,
        67,
        70,
        70,
    ]
    assert pension_age_for(1962, birth_years_per_step=0) == 70


@pytest.mark.parametrize(
    "bad",
    [
        {"final_age": 65},
        {"birth_years_per_step": -1},
        {"birth_years_per_step": 20},
    ],
)
def test_rejects_bad_schedules(bad):
    with pytest.raises(ValueError):
        phase_in(**bad)
