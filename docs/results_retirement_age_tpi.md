# Transition-path effect of raising Japan's pension age

Real Japan demographics (UN, code 392). Percent change vs the age-65 baseline transition at several horizons (years from the 2025 start), then the net present value of the reform-minus-baseline change over the first decade at 1/2/3% discount rates (OG-Core npv_table), as a share of first-year GDP and in trillion yen at Japan's FY2023 GDP. People already drawing a pension keep it; the new age applies at once, with no phase-in and no choice of claiming age. Read directions and rough magnitudes, not the last digit.

## Time paths

### 65 to 68

| Year | Y (%) | C (%) | K (%) | L (%) | Pension/GDP (base -> reform) |
|---|---|---|---|---|---|
| +0 | +0.25 | -0.57 | +0.04 | +0.40 | 0.101 -> 0.103 |
| +1 | +0.32 | -0.57 | +0.19 | +0.42 | 0.101 -> 0.099 |
| +5 | +0.51 | -0.60 | +0.53 | +0.50 | 0.103 -> 0.092 |
| +10 | +0.75 | -0.65 | +0.96 | +0.59 | 0.107 -> 0.094 |
| +20 | +1.49 | -0.82 | +2.32 | +0.87 | 0.121 -> 0.108 |

### 65 to 70

| Year | Y (%) | C (%) | K (%) | L (%) | Pension/GDP (base -> reform) |
|---|---|---|---|---|---|
| +0 | +0.38 | -0.89 | +0.07 | +0.62 | 0.101 -> 0.103 |
| +1 | +0.50 | -0.89 | +0.29 | +0.66 | 0.101 -> 0.100 |
| +5 | +0.87 | -0.94 | +0.97 | +0.80 | 0.103 -> 0.085 |
| +10 | +1.25 | -1.06 | +1.63 | +0.96 | 0.107 -> 0.087 |
| +20 | +2.49 | -1.40 | +3.86 | +1.46 | 0.121 -> 0.098 |

## Net present value of the change, first 10 years


**65 to 68** (share of first-year GDP and trillion yen at FY2023 GDP; pensions are reform minus baseline, so negative is a saving):

| Variable | 1.0% | 2.0% | 3.0% |
|---|---|---|---|
| Pensions ($Pensions_{t}$) | -7.7% of GDP (¥-46 tn) | -7.3% of GDP (¥-43 tn) | -6.9% of GDP (¥-41 tn) |
| GDP ($Y_t$) | 4.7% of GDP (¥28 tn) | 4.5% of GDP (¥27 tn) | 4.2% of GDP (¥25 tn) |
| Labor ($L_t$) | 0.0139 (model units) | 0.0133 (model units) | 0.0127 (model units) |

**65 to 70** (share of first-year GDP and trillion yen at FY2023 GDP; pensions are reform minus baseline, so negative is a saving):

| Variable | 1.0% | 2.0% | 3.0% |
|---|---|---|---|
| Pensions ($Pensions_{t}$) | -11.1% of GDP (¥-66 tn) | -10.4% of GDP (¥-62 tn) | -9.8% of GDP (¥-59 tn) |
| GDP ($Y_t$) | 7.8% of GDP (¥46 tn) | 7.4% of GDP (¥44 tn) | 7.0% of GDP (¥42 tn) |
| Labor ($L_t$) | 0.0223 (model units) | 0.0213 (model units) | 0.0204 (model units) |

## What this adds over the steady state

**Correction.** An earlier version of this page moved the pension age for everyone, which also stopped pensions already being paid. These results protect them, so the first-year saving disappears and the gains are smaller.

The pension bill is slightly higher in the first year. That comes from OG-Core's benefit formula, where longer working lives raise the benefit multiple for everyone, including people already retired.

The steady-state comparison found labor up, the pension bill down, and capital slightly lower. The transition traces the path on Japan's aging population. The pension bill is the headline a finance ministry watches: under the age-70 reform it is 2.1 points of GDP below the baseline after 10 years and 2.3 after 20, and the NPV table above discounts that saving over the first decade. By year 20, capital is +2.3 percent under the age-68 reform and +3.9 percent under 70, and output +2.5 percent under 70.

Where the capital comes from. OG-Core holds government purchases at a fixed share of GDP for the first 20 years, so the budget gain from the move to a pension age of 70 goes to paying down debt: by year 20, debt is 1.16 times GDP against 1.62 in the baseline. Lower debt frees household saving for private capital. That, not extra household saving, is what lifts capital: household wealth is 1.3 percent lower (households save less), while capital is +3.9 percent at year 20. After year 20 OG-Core's closure rule brings debt back to its target, and capital ends the path -1.3 percent from baseline. Most of the capital gain along the transition is therefore a consequence of using the proceeds to pay down debt, as OG-Core's fiscal closure does.

Year 20 is where OG-Core's closure rule switches, and the output gain is near its peak there; it mostly fades later. If the government spends the savings instead of paying down debt, year-20 output under age 70 is about 0.1 percent above baseline (scripts/closure_experiment.py and grandfather_experiment.py). The baseline also leaves out the macroeconomic slide, so its pension bill rises more than the 2024 official valuation shows.

These runs use household-solver changes that are not yet in a released OG-Core version.

The magnitudes are indicative, not final, so read the shape of the paths and the sign of the NPV, not the last digit. The reported quantities are reform-minus-baseline differences, in which the single-period resource-constraint errors at t=2 and t=120 cancel.
