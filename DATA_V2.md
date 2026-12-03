# Data Documentation — Kazakhstan Oil Price Risk Monitor V2

## 1. Dataset Overview

The V2 dataset was developed to support monthly forecasting and downside risk assessment of Brent crude oil prices expressed in Kazakhstani tenge.

| Attribute | Description |
|---|---|
| Dataset version | V2 |
| Frequency | Monthly |
| Start date | January 2016 |
| End date | October 2026 |
| Total observations | 130 |
| Geographic focus | Kazakhstan |
| Primary data sources | FRED and National Bank of Kazakhstan |
| Processing language | Python |
| Final dataset | `data/processed/monthly_v2_oil_risk_dataset.csv` |

The dataset combines international oil prices and domestic exchange rates into a single currency-adjusted economic indicator.

## 2. Evolution of the Dataset

The original project used annual fiscal data for 2007–2025 to investigate Kazakhstan's dependence on oil-sector tax receipts.

However, the annual dataset contained only 19 observations, limiting the reliability of forecasting experiments, model comparison, and out-of-sample evaluation.

The research was therefore redesigned around a monthly currency-adjusted oil price indicator.

| Dataset | Frequency | Period | Observations |
|---|---|---|---:|
| Original fiscal dataset | Annual | 2007–2025 | 19 |
| Monthly V1 | Monthly | January 2021 – December 2025 | 60 |
| Monthly V2 | Monthly | January 2016 – October 2026 | 130 |

The transition from V1 to V2 increased the number of monthly observations by approximately 116.67%.

The starting date of January 2016 was selected to focus on the period following Kazakhstan's transition to a floating exchange-rate regime in 2015.

The expanded dataset provides additional historical information and allows larger training and validation samples. However, a longer historical sample does not automatically guarantee better forecasting accuracy.

## 3. Data Sources

### 3.1. Brent Crude Oil Price

- Provider: Federal Reserve Bank of St. Louis.
- Database: Federal Reserve Economic Data (FRED).
- Series identifier: MCOILBRENTEU.
- Series name: Crude Oil Prices: Brent — Europe.
- Frequency: Monthly.
- Unit: USD per barrel.
- Source file: `data/raw/MCOILBRENTEU.xlsx`.
- Download date: December 1, 2026.
- Source URL: https://fred.stlouisfed.org/series/MCOILBRENTEU

The published monthly Brent series is used directly without additional averaging, interpolation, or seasonal adjustment.

The original workbook is retained in the raw data directory.

### 3.2. USD/KZT Exchange Rate: 2016–2022

- Provider: National Bank of Kazakhstan.
- Frequency used: Monthly.
- Unit: KZT per USD.
- Source format: PDF statistical tables.

Source files:

- `usd_kzt_annual_avg_2016.pdf`
- `usd_kzt_annual_avg_2017.pdf`
- `usd_kzt_annual_avg_2018.pdf`
- `usd_kzt_annual_avg_2019.pdf`
- `usd_kzt_annual_avg_2020.pdf`
- `usd_kzt_annual_avg_2021.pdf`
- `usd_kzt_annual_avg_2022.pdf`

The source tables contain monthly, quarterly, and annual exchange-rate averages.

The processing script identifies the USD row and extracts the twelve monthly observations while excluding quarterly and annual aggregates.

A total of 84 monthly observations were extracted.

### 3.3. USD/KZT Exchange Rate: 2023–2025

- Provider: National Bank of Kazakhstan.
- Source format: Excel workbooks.
- Frequency used: Monthly.
- Unit: KZT per USD.

Source files:

- `usd_kzt_annual_avg_2023.xlsx`
- `usd_kzt_annual_avg_2024.xlsx`
- `usd_kzt_annual_avg_2025.xlsx`

The processing script identifies the USD currency code and the corresponding monthly columns.

Published values are preserved without unnecessary rounding.

A total of 36 monthly observations were extracted.

### 3.4. USD/KZT Exchange Rate: 2026

The 2026 monthly exchange-rate observations were constructed from the daily official exchange-rate workbook.

Source file:

`data/raw/Официальные (рыночные) курсы валют (1).xlsx`

Source URL:

https://nationalbank.kz/ru/exchangerates/ezhednevnye-oficialnye-rynochnye-kursy-valyut

The daily source contains 2,161 dated observations covering January 1, 2021, through December 1, 2026.

For the fixed V2 dataset, only observations from January through October 2026 were used.

Monthly exchange-rate averages were approximated using weekday observations.

This approximation was selected following a comparison of alternative aggregation methods against published historical monthly averages.

Exact download dates for all National Bank source files have not been independently verified.

## 4. Exchange-Rate Aggregation Methodology

Two alternative methods were evaluated using the overlapping historical period from January 2021 through December 2025.

### Method A: Calendar-Day Average

The arithmetic mean of all dated daily exchange-rate observations within each calendar month.

This method includes weekend and holiday observations, during which official exchange rates may remain unchanged.

### Method B: Weekday Average

The arithmetic mean of observations corresponding to Monday through Friday.

This method excludes Saturdays and Sundays but does not explicitly remove all public holidays.

Both methods were compared with published monthly exchange-rate averages.

| Metric | Calendar-day average | Weekday average |
|---|---:|---:|
| Observations | 60 | 60 |
| MAE | 0.299784 | 0.165166 |
| RMSE | 0.516976 | 0.330789 |
| Mean difference | 0.174491 | 0.065681 |
| Maximum absolute difference | 2.569355 | 1.489130 |

The weekday aggregation method produced smaller discrepancies relative to the published monthly averages.

Its MAE was approximately 44.90% lower than that of the calendar-day method.

Consequently, the weekday method was selected to approximate the monthly exchange rate for January–October 2026.

This result does not establish that the weekday method exactly reproduces the official National Bank methodology.

Published monthly averages are retained for 2016–2025, while weekday-based approximations are explicitly identified for 2026.

Supporting files:

- `src/monthly_v2_fx_methodology.py`
- `outputs/monthly_v2/fx_methodology_comparison.csv`
- `outputs/monthly_v2/fx_methodology_metrics.csv`

## 5. Target Variable Construction

The target variable is defined as:

Y(t) = Brent(t) × FX(t)

Where:

- Brent(t) is the monthly average Brent crude oil price in USD per barrel.
- FX(t) is the monthly average USD/KZT exchange rate in KZT per USD.
- Y(t) is the currency-adjusted oil price proxy in KZT per barrel.

The indicator reflects the combined influence of international oil price movements and changes in the exchange rate.

A depreciation of the tenge may partially offset a decline in the international oil price when the price is expressed in domestic currency.

The monthly percentage change is calculated as:

Change(t) = 100 × [Y(t) / Y(t−1) − 1]

The first observation has no previous month within the dataset. Its monthly percentage change is therefore recorded as missing.

The target is the product of monthly averages, not the average of daily products.

It must not be interpreted as:

- Actual government oil revenue.
- National Fund tax receipts.
- Kazakhstan's realized oil export price.
- An official measure of fiscal oil dependence.
- The state budget deficit.

## 6. Data Dictionary

| Variable | Type | Unit | Description |
|---|---|---|---|
| `month` | Date | YYYY-MM | Monthly observation date |
| `brent_usd_per_barrel` | Numeric | USD/barrel | Published monthly Brent price |
| `usdkzt_kzt_per_usd` | Numeric | KZT/USD | Published or approximated monthly exchange rate |
| `oil_price_kzt_per_barrel` | Numeric | KZT/barrel | Constructed target variable |
| `oil_price_monthly_change_pct` | Numeric | Percent | Monthly percentage change in the target |
| `brent_source` | Text | — | Brent source identifier |
| `fx_source_file` | Text | — | Original exchange-rate source file |
| `fx_aggregation_method` | Text | — | Exchange-rate aggregation methodology |
| `split` | Category | — | Training, validation, or test assignment |

The source and aggregation fields are retained to support traceability and reproducibility.

## 7. Data Processing Pipeline

The V2 processing pipeline separates original source files from processed analytical datasets.

Raw source files are preserved in `data/raw/`.

Processed datasets are generated through Python scripts and stored in `data/processed/`.

| Step | Processing script | Purpose |
|---|---|---|
| 1 | `monthly_v2_extract_fx.py` | Extract monthly FX observations from 2016–2022 PDFs |
| 2 | `monthly_v2_extract_fx_excel.py` | Extract 2023–2025 FX observations and combine historical series |
| 3 | `monthly_v2_inspect_daily_fx.py` | Inspect daily exchange-rate source data |
| 4 | `monthly_v2_fx_methodology.py` | Compare monthly aggregation methods |
| 5 | `monthly_v2_extract_fx_2026.py` | Construct 2026 monthly FX approximations |
| 6 | `monthly_v2_build_dataset.py` | Merge Brent and FX, construct target, and assign sample splits |
| 7 | `monthly_v2_data_audit.py` | Compare overlapping V1 and V2 observations |

The pipeline uses date-based merging rather than relying on the original row order of the source files.

Intermediate datasets are retained to allow inspection of individual processing stages.

## 8. Processed Data Files

| File | Observations |
|---|---:|
| `monthly_v2_fx_2016_2022.csv` | 84 |
| `monthly_v2_fx_2023_2025.csv` | 36 |
| `monthly_v2_fx_2016_2025.csv` | 120 |
| `monthly_v2_fx_2026.csv` | 10 |
| `monthly_v2_fx_2016_2026.csv` | 130 |
| `monthly_v2_oil_risk_dataset.csv` | 130 |

The final dataset is the common input for econometric diagnostics, model estimation, rolling-origin validation, final testing, and forecasting.

## 9. Data Quality Checks

The processing scripts implement automated checks for:

- Missing monthly observations.
- Duplicate dates.
- Chronological consistency.
- Unexpected sample size.
- Missing Brent and exchange-rate values.
- Non-finite numeric values.
- Non-positive price and exchange-rate values.
- Incorrect target calculations.
- Incorrect sample split sizes.
- Unmatched dates during data merging.

The final dataset contains 130 consecutive monthly observations.

No missing values were identified in the Brent, USD/KZT, or target series.

No interpolation, forward filling, or artificial observations were introduced.

The only expected missing analytical value is the first monthly percentage change.

## 10. V1 and V2 Data Consistency Audit

The two monthly datasets were compared over their common historical period, January 2021–December 2025.

The comparison covers 60 matched monthly observations.

| Metric | Brent | USD/KZT | Target |
|---|---:|---:|---:|
| Mean difference | 0.000000 | −0.174491 | −16.569841 |
| MAE | 0.000000 | 0.299781 | 26.941613 |
| RMSE | 0.000000 | 0.516982 | 53.590810 |
| Maximum absolute difference | 0.000000 | 2.569400 | 301.262150 |
| Mean absolute percentage difference | 0.000000% | 0.064207% | 0.064207% |
| Correlation | 1.000000 | 0.999901 | 0.999976 |

The Brent observations match exactly across both dataset versions.

Small exchange-rate discrepancies arise from the use of calendar-day averages in V1 and published monthly averages in V2.

The largest relative discrepancy in the constructed target was approximately 0.514% in March 2022.

The audit indicates strong internal consistency between the two dataset versions.

However, consistency between versions does not constitute independent verification of the original source values.

Supporting files:

- `outputs/monthly_v2/v1_v2_data_overlap.csv`
- `outputs/monthly_v2/v1_v2_data_audit_metrics.csv`

## 11. Sample Partitioning

The final dataset is divided chronologically into three subsets.

| Subset | Period | Observations | Share |
|---|---|---:|---:|
| Training | January 2016 – December 2022 | 84 | 64.62% |
| Validation | January 2023 – December 2025 | 36 | 27.69% |
| Test | January 2026 – October 2026 | 10 | 7.69% |
| Total | January 2016 – October 2026 | 130 | 100% |

The initial training period is used for preliminary econometric diagnostics and initial model estimation.

The validation period is used for model comparison and selection.

The test period is used for the formal final evaluation of the frozen forecasting system.

Random splitting is not applied because it would violate the chronological structure of the forecasting problem.

## 12. Prevention of Data Leakage

The forecasting pipeline follows an expanding-window rolling-origin methodology.

For each forecast month, the model is estimated using observations from preceding months only.

The actual value of the forecast month is not included in the corresponding estimation window.

Prediction interval calibration uses historical forecast errors available before the relevant forecast origin.

External-variable models use lagged information rather than realized future Brent prices or exchange rates.

Model specifications and selection rules were documented before the formal validation and test procedures.

The selected forecasting model, prediction interval method, and warning policy were frozen before the final test.

Nevertheless, some 2026 source values were visible during data preparation, and historical release dates have not been fully reconstructed.

Therefore, the evaluation is described as pseudo-out-of-sample rather than a completely blind real-time forecasting experiment.

## 13. Descriptive Statistics

The following descriptive statistics refer exclusively to the initial training period.

| Variable | Mean | Standard deviation | Minimum | Maximum |
|---|---:|---:|---:|---:|
| Brent, USD/barrel | 63.78 | 20.59 | 18.38 | 122.71 |
| USD/KZT | 384.95 | 48.66 | 312.24 | 497.18 |
| Target, KZT/barrel | 25,039.41 | 10,668.43 | 7,973.06 | 58,294.36 |
| Monthly target change, % | 2.27 | 12.62 | −39.58 | 54.06 |

The training sample demonstrates substantial variation in international oil prices, exchange rates, and the constructed target.

The target series contains periods of both rapid appreciation and severe decline.

## 14. Treatment of Extreme Observations

Extreme monthly movements were identified during preliminary time-series analysis.

| Month | Target monthly change |
|---|---:|
| March 2020 | −37.23% |
| April 2020 | −39.58% |
| May 2020 | +54.06% |
| June 2020 | +31.94% |
| March 2022 | +38.15% |

These observations were retained rather than removed or winsorized.

Large market movements are economically relevant to a downside risk monitoring system. Removing them could understate historical volatility and reduce the usefulness of risk assessment.

Their interpretation as market-related movements is economically plausible, although individual source observations have not been independently verified against additional providers.

## 15. Data Integrity and Reproducibility

The final analytical dataset is included in the SHA-256 integrity verification procedure.

The frozen system selection file records hashes for nineteen files associated with the selected forecasting system and its validation procedure.

These hashes are verified before final evaluation and forecast generation.

This mechanism helps detect modifications to frozen analytical inputs and specifications.

It does not establish the accuracy of the original external data providers.

Key integrity files:

- `PREREGISTRATION_V2.md`
- `outputs/monthly_v2/point_model_selection.json`
- `outputs/monthly_v2/system_selection.json`

## 16. Data Limitations

The following limitations must be considered when interpreting the results:

1. The target is a constructed economic proxy rather than an official fiscal revenue measure.
2. The historical sample begins in 2016 and excludes earlier exchange-rate regimes.
3. The 2026 exchange-rate observations are weekday-based approximations.
4. Public holidays are not explicitly excluded from weekday aggregation.
5. Historical release dates and data revisions have not been fully verified.
6. Exact download dates are unavailable for some source files.
7. The final test period contains only ten observations.
8. Historical economic relationships may change over time.
9. The fixed dataset ends in October 2026 and requires updating before generating a current forecast.
10. Source consistency checks do not replace independent source verification.

## 17. Current Development Status

The fixed V2 dataset, extraction scripts, processing pipeline, quality checks, and internal consistency audit have been completed locally.

The dataset has been successfully used for econometric diagnostics, forecasting model comparison, prediction interval evaluation, early warning analysis, and final forecast generation.

The remaining data-related tasks include:

- Completing the source provenance ledger.
- Documenting publication dates and release availability.
- Independently verifying selected source observations.
- Implementing and testing an operational monthly update procedure.
- Publishing the V2 backend to the shared repository.

The original annual dataset and the monthly V1 dataset are preserved separately for historical comparison and research transparency.