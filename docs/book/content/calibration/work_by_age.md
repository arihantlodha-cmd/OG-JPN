# Work in old age

OG-Core's default disutility of work is a US calibration. With it, OG-Japan's older people work far more than Japan's do. `ogjpn.work_by_age` can scale the disutility of work from age 60 so that hours relative to ages 55 to 59 match employment rates in the 2025 Labour Force Survey (Statistics Bureau of Japan).

| Age | Employment rate, percent | Relative to 55 to 59 |
|---|---|---|
| 55 to 59 | 83.9 | 1.00 |
| 60 to 64 | 74.9 | 0.89 |
| 65 to 69 | 54.5 | 0.65 |
| 70 to 74 | 36.2 | 0.43 |
| 75 and over | 12.6 | 0.15 |

```python
Calibration(p, old_age_work="japan")
Calibration(p, earnings_profiles="japan", old_age_work="japan")
```

The default is unchanged, so published results still reproduce.

## What it changes in the steady state

| Earnings option | Hours at 75 and over, relative to 55 to 59 | Pension share of pension plus work income, 65 and over | Output |
|---|---|---|---|
| `default` | 0.50 to 0.15 | 39 to 52 percent | -11.0 percent |
| `japan` | 0.46 to 0.15 | 49 to 62 percent | -6.6 percent |
| `japan_shape` | 0.45 to 0.15 | 48 to 61 percent | -6.6 percent |

The survey comparison for the third column is 70 percent: in the 2025 Comprehensive Survey of Living Conditions, elderly households get 61.3 percent of income from pensions and 25.9 percent from work. The option closes part of the gap and leaves the rest open.

Output falls because older people work less and nothing else is changed to offset it. Use the same setting in the baseline and the reform.

**Limits.** Employment rates ignore the shorter hours of older workers, so work in old age is probably still too high. There is one factor per age, the same for every income group. Survey employment is by person and the pension comparison is by household. The factors jump at 75 because the survey's last band is 75 and over. They were fitted in the steady state, for `S=80` and this calibration: a change to the pension, tax or earnings inputs needs a new fit.
