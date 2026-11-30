(Chap_Validation)=
# Validation against Japan

How well does the calibrated model match Japan? Figures are from the default calibration (progressive income tax, Japan's two-tier pension in yen) on OG-Core 0.24.6.

## Pension outlays: compare the first year, not the steady state

The steady state describes Japan's **terminal** stable population, which is far older than today's, so its pension bill is not comparable to Japan's current spending. The right comparison is the first year of the transition path, which starts from today's population.

| Public pension outlays / GDP | Model | Japan |
|---|---|---|
| First year of the transition (2025) | **0.101** | **0.104** (MHLW: pensions 58.9 trillion yen of social security benefits, FY2022 budget basis, [source](https://www.mhlw.go.jp/content/000973207.pdf)) |
| 10 years on | 0.107 | |
| 20 years on | 0.121 | |
| Steady state | 0.120 | |

Fed Japan's demographics, its pension formula, and its tax data, the model reproduces Japan's pension bill within 0.3 points of GDP, and shows it rising by about two points over the next two decades as the population ages further.

## Steady-state ratios

| Ratio | Model | Japan | |
|---|---|---|---|
| Interest rate `r` | 0.042 | ~0.01-0.04 (see note) | just above the range |
| Government debt / GDP | 2.00 | 2.14 gross, 2024 ([IMF WEO GGXWDG_NGDP](https://www.imf.org/external/datamapper/GGXWDG_NGDP@WEO/JPN); 213.6 in a later vintage) | set as an input, not matched |
| Tax revenue / GDP (incl. social insurance) | 0.318 | 0.344, 2022 ([OECD Revenue Statistics 2024, Japan](https://www.oecd.org/tax/revenue-statistics-japan.pdf)) | close |
| Personal income tax / GDP | 0.057 | 0.053 (national accounts, FY2023); 0.064 (OECD, 2021) | close, see {ref}`Chap_Taxes` |
| Capital / GDP `K/Y` | 4.50 | ~5.4 (Penn World Table) | consistent with the source-matched benchmark |
| Household wealth / GDP | 5.67 | 3.69 (national accounts, excl. land) | high |
| Consumption / GDP `C/Y` | 0.74 | 0.53-0.55, 2019-2024 (World Bank [NE.CON.PRVT.ZS](https://api.worldbank.org/v2/country/JPN/indicator/NE.CON.PRVT.ZS?format=json&date=2019:2024)) | high |
| Private investment / GDP `I/Y` | 0.17 | 0.27-0.28 total gross fixed capital formation incl. public, 2019-2024 (World Bank [NE.GDI.FTOT.ZS](https://api.worldbank.org/v2/country/JPN/indicator/NE.GDI.FTOT.ZS?format=json&date=2019:2024)) | low (concepts differ) |

The right benchmark for tax revenue is the OECD tax-to-GDP ratio (34.4 percent in 2022, including social security contributions). The IMF's figure of about 37 percent of GDP (36.9 in 2023, 37.5 in 2022; same source as below) is total general government revenue, which also includes non-tax revenue such as property income, so it overstates the gap a tax-only model should close.

## What matches

The fiscal and demographic side is close to Japan: the pension bill is within 0.3 points of GDP, tax revenue is 2.6 points below the OECD figure, and the interest rate is just above the indicative range. The debt ratio is set directly as an input. The pension bill, the tax take, and the interest rate were not targeted; they follow from Japan's population, pension formula, tax schedule, and debt.

Note on `r`: there is no single observed counterpart. The low end of the range is close to Japan's 10-year government bond yield, 0.725 percent on 29 March 2024 and 1.485 percent on 31 March 2025 (MOF Debt Management Reports [2024](https://www.mof.go.jp/jgbs/publication/debt_management_report/2024/saimu2024-3-2.pdf) and [2025](https://www.mof.go.jp/jgbs/publication/debt_management_report/2025/saimu2025-1-1.pdf)); the high end is the implied net return on capital from the Penn World Table figures used above, `gamma / (K/Y) - delta` = 0.43 / 5.4 - 0.05, about 0.03, rounded up to allow for measurement error. Treat the range as indicative.

## The capital-output ratio is not a free parameter

In the steady state, `K/Y = gamma / (r + delta)` exactly, from the firm's first-order condition. A low return and a high capital share together force a high `K/Y`, and both are real inputs here: `r` is just above the indicative Japan range and `gamma = 0.43` is the Penn World Table capital share. The ~3.0-3.5 figure often quoted for Japan uses a narrow net-capital concept. Measured from the same source as `gamma` (Penn World Table capital stock over real GDP, FRED `RKNANPJPA666NRUG` and `RGDPNAJPA666NRUG`), Japan's ratio is about 5.4, so the model's 4.50 is not too high. `K/Y` should not be tuned down.

## Consumption runs high because government purchases are squeezed

`G` is the residual that closes the government budget, so when revenue falls short, `G` is squeezed and output the government would buy shows up as household consumption instead. Adding Japan's full social insurance lifted revenue from 25.9 to 32.2 percent of GDP and brought `C/Y` down from 0.79, and the progressive income tax lifted it to 33.3 percent and `C/Y` to 0.73 under that earlier specification. Taxing capital income at Japan's effective rate (5.7 percent, {ref}`Chap_Taxes`) rather than progressively brought revenue back to 31.8 percent, with `C/Y` at 0.74. The remaining gap has a ceiling the model cannot remove: Japan's general government spent 39.2 percent of GDP and collected 36.9 percent in 2023 (IMF Public Finances in Modern History, [revenue](https://www.imf.org/external/datamapper/rev@FPP/JPN), [expenditure](https://www.imf.org/external/datamapper/exp@FPP/JPN)), funding the difference by borrowing. A steady state with a fixed debt ratio must balance, so it cannot reproduce a government that permanently spends more than it collects. One measurable consequence of the high consumption share: in the model each point of consumption tax raises about 3.9 trillion yen (at FY2023 GDP), against about 3.0 trillion in Japan (the FY2024 budget puts the national consumption tax, which is 7.8 of the 10 points ([NTA](https://www.nta.go.jp/taxes/shiraberu/taxanswer/shohi/6303.htm)), at 23.8 trillion yen, [MOF](https://www.mof.go.jp/policy/budget/report/revenue_and_expenditure/fy2024/0604a.html); 23.8 / 7.8 is about 3.05 trillion per point), so consumption-tax revenue is overstated by roughly the same third.

## Household wealth

Household wealth is 5.67 times GDP in the model against 3.69 in the national accounts (excluding land). In the model, household wealth is the domestic capital stock plus the domestically held share of government debt, so the high `K/Y`, combined with Japan's debt, carries through. Whether the remaining gap reflects the treatment of foreign assets or of pension wealth is an open question.

## The debt path along the transition

Debt does not stay at its target along the transition. Government purchases are fixed at `alpha_G` times GDP for the first 20 years (OG-Core's `tG1`), and because today's pension bill (10.1 percent of GDP) is below its long-run level (12.0 percent), the government runs surpluses and debt falls from 2.0 to about 1.6 times GDP by year 20. OG-Core's debt-closure rule then adjusts purchases to bring debt back to target: purchases jump to about 10.4 percent of GDP in year 20 and settle back toward 6 percent as debt returns to 2.0 by around year 40. The jump is a feature of the closure rule, not of Japan. It affects baseline and reform alike, so it largely differences out of reform comparisons, but year-20 levels of `G` should not be read literally.
