# Changelog

## Unreleased
- Work from age 60 can be matched to Japanese employment rates by age (`old_age_work="japan"`, ogjpn.work_by_age). Off by default.
- Works without a network: if the UN population download fails, a saved copy is used, with a warning (ogjpn.demographics_snapshot).
- `ogjpn.pension_age.phase_in()`: pension age increases phased in by birth year.
- `examples/what_if.py`: the long-run effect of a pension age, consumption tax or benefit change in one command.
- Japanese earnings profiles from the 2025 Basic Survey on Wage Structure, as an option (ogjpn.earnings). Off by default.
- Basic pension boost scenarios: the macroeconomic slide applied by lifetime-income group (scripts/pension_boost*.py).
- Pension age transitions keep pensions already in payment (earlier results stopped them; documentation corrected).
- Sensitivity, budget-closure and macroeconomic slide experiments.

## 0.1.0 (not yet tagged)
- Japan demographics (UN World Population Prospects), two-tier public pension, progressive income tax fitted to
  National Tax Agency data, consumption tax, observed initial wealth.
- Steady state and transition path for consumption tax, pension age and replacement rate reforms.
- Documentation site and continuous integration.
