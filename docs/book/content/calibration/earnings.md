# Earnings by age and group

OG-Core's default earnings profiles come from US tax data. `ogjpn.earnings` can replace two features with Japanese data from the 2025 Basic Survey on Wage Structure (Ministry of Health, Labour and Welfare).

| Feature | OG-Core default | Japanese option |
|---|---|---|
| Age shape | US profile, highest near 60 | Scheduled pay of full-time workers: highest at 55 to 59, then 17 percent lower at 60 to 64 and 28 percent lower at 65 to 69 |
| Spread at ages 20 to 64 (Gini) | 0.39 | 0.23 |

```python
Calibration(p, earnings_profiles="japan")        # age shape and spread
Calibration(p, earnings_profiles="japan_shape")  # age shape only
```

The default is unchanged, so published results still reproduce. The same survey is used for earnings by Imrohoroglu, Kitao and Yamada (2018, RIETI Discussion Paper 18-E-064) and Chen (2025, KIER Discussion Paper 1111).

**Limits.** The survey covers employees. These tables cover full-time workers and leave out bonuses, so the spread is probably too small. One year's cross-section stands in for a lifetime. The seven groups are OG-Core's: Japan publishes no lifetime-income groups. After 67 the profiles follow OG-Core.
