# Data Sources and Methodology — V2

## 1. Project Overview

**Project title:** Kazakhstan Oil Price Risk Monitor: A Currency-Adjusted Early Warning System

**Country:** Republic of Kazakhstan

**Repository:** `kz-oil-revenue-dependence`

**Observation period:** January 2016 – October 2026

**Data frequency:** Monthly

**Total observations:** 130

**Forecast horizon:** One month ahead

**Evaluation framework:** Pseudo-out-of-sample rolling-origin forecasting

The project monitors currency-adjusted international oil price conditions relevant to Kazakhstan. It combines international Brent crude oil prices and the USD/KZT exchange rate to construct a monthly oil price risk indicator expressed in Kazakhstani tenge.

The original annual fiscal revenue analysis has been archived in `docs/archive/SOURCES_ANNUAL_V0.md`.

## 2. Target Variable

The dependent variable is constructed as follows:

**Y(t) = Brent(t) × USD/KZT(t)**

Where:

- Y(t) — currency-adjusted Brent oil price in KZT per barrel.
- Brent(t) — monthly average Brent crude oil price in USD per barrel.
- USD/KZT(t) — monthly average exchange rate in KZT per USD.

**Variable name:** `oil_price_kzt_per_barrel`

The indicator represents the product of two monthly averages rather than the monthly average of daily currency-adjusted oil prices.

It is a proxy for external oil price conditions and should not be interpreted as actual oil export revenue, government revenue, National Fund inflows, or an official measure of fiscal dependence.

## 3. Primary Data Sources

### 3.1. Brent Crude Oil Price

- **Original provider:** U.S. Energy Information Administration (EIA).
- **Distribution platform:** Federal Reserve Economic Data (FRED), Federal Reserve Bank of St. Louis.
- **Series name:** Crude Oil Prices: Brent – Europe.
- **Series ID:** `MCOILBRENTEU`.
- **Frequency:** Monthly.
- **Unit:** USD per barrel.
- **Selected period:** January 2016 – October 2026.
- **Raw file:** `data/raw/MCOILBRENTEU.xlsx`.
- **Worksheet:** `Monthly`.
- **Processed variable:** `brent_usd_per_barrel`.
- **Source:** https://fred.stlouisfed.org/series/MCOILBRENTEU

The published monthly observations are extracted directly from the source workbook. No additional averaging, interpolation, or smoothing is applied.

### 3.2. USD/KZT Exchange Rate: 2016–2022

- **Provider:** National Bank of Kazakhstan.
- **Frequency:** Monthly.
- **Unit:** KZT per USD.
- **Method:** Extraction of officially published monthly average exchange rates from annual statistical documents.
- **Observations:** 84.
- **Source:** https://nationalbank.kz/

**Raw files:**

- `data/raw/usd_kzt_annual_avg_2016.pdf`
- `data/raw/usd_kzt_annual_avg_2017.pdf`
- `data/raw/usd_kzt_annual_avg_2018.pdf`
- `data/raw/usd_kzt_annual_avg_2019.pdf`
- `data/raw/usd_kzt_annual_avg_2020.pdf`
- `data/raw/usd_kzt_annual_avg_2021.pdf`
- `data/raw/usd_kzt_annual_avg_2022.pdf`

Although the filenames contain `annual_avg`, the monthly values within these documents are used in V2.

**Extraction script:** `src/monthly_v2_extract_fx.py`

### 3.3. USD/KZT Exchange Rate: 2023–2025

- **Provider:** National Bank of Kazakhstan.
- **Frequency:** Monthly.
- **Unit:** KZT per USD.
- **Method:** Extraction of officially published monthly average exchange rates from Excel workbooks.
- **Observations:** 36.
- **Source:** https://nationalbank.kz/

**Raw files:**

- `data/raw/usd_kzt_annual_avg_2023.xlsx`
- `data/raw/usd_kzt_annual_avg_2024.xlsx`
- `data/raw/usd_kzt_annual_avg_2025.xlsx`

**Extraction script:** `src/monthly_v2_extract_fx_excel.py`

The extracted monthly observations are combined with the 2016–2022 exchange rate series.

### 3.4. USD/KZT Exchange Rate: January–October 2026

- **Provider:** National Bank of Kazakhstan.
- **Original frequency:** Daily.
- **Processed frequency:** Monthly.
- **Unit:** KZT per USD.
- **Observations:** 10 monthly values.
- **Raw file:** `data/raw/Официальные (рыночные) курсы валют (1).xlsx`.
- **Source:** https://nationalbank.kz/

The monthly exchange rate is approximated using the arithmetic mean of available Monday–Friday daily exchange rate observations within each calendar month.

The resulting values are identified as `weekday_mean` rather than official published monthly averages.

**Extraction script:** `src/monthly_v2_extract_fx_2026.py`

## 4. Exchange Rate Aggregation Methodology

Two aggregation approaches were compared against officially published monthly average exchange rates using the overlapping period January 2021 – December 2025.

| Aggregation method | MAE (KZT) | RMSE (KZT) |
|---|---:|---:|
| Calendar-day mean | 0.2998 | 0.5170 |
| Weekday mean | 0.1652 | 0.3308 |

The weekday mean was selected because it produced smaller discrepancies relative to the official monthly reference series.

The comparison used 60 overlapping monthly observations.

**Methodology script:** `src/monthly_v2_fx_methodology.py`

This approximation does not necessarily reproduce the National Bank's exact official aggregation procedure. Weekdays may include public holidays, and official publication conventions may differ.

The aggregation method was selected using pre-test observations rather than the 2026 test-period forecast performance.

## 5. Data Processing Pipeline

The monthly dataset is constructed through the following stages:

1. Extract official monthly USD/KZT observations from PDF documents for 2016–2022.
2. Extract official monthly USD/KZT observations from Excel workbooks for 2023–2025.
3. Compare alternative exchange rate aggregation methods.
4. Calculate monthly weekday-average exchange rates for January–October 2026.
5. Extract monthly Brent prices from the FRED workbook.
6. Merge Brent and exchange rate observations by calendar month.
7. Construct the currency-adjusted oil price indicator.
8. Calculate monthly percentage changes.
9. Assign chronological training, validation, and test periods.
10. Perform data quality and consistency checks.

**Dataset construction script:** `src/monthly_v2_build_dataset.py`

**Final processed dataset:** `data/processed/monthly_v2_oil_risk_dataset.csv`

## 6. Dataset Variables

| Variable | Description | Unit |
|---|---|---|
| `month` | Monthly observation date | Date |
| `brent_usd_per_barrel` | Monthly average Brent price | USD/barrel |
| `usdkzt_kzt_per_usd` | Monthly average or approximated exchange rate | KZT/USD |
| `oil_price_kzt_per_barrel` | Currency-adjusted Brent price | KZT/barrel |
| Monthly percentage change | Change relative to the preceding month | % |
| `split` | Chronological sample assignment | Category |

## 7. Chronological Data Partition

| Sample | Period | Observations |
|---|---|---:|
| Training | January 2016 – December 2022 | 84 |
| Validation | January 2023 – December 2025 | 36 |
| Test | January 2026 – October 2026 | 10 |
| Total | January 2016 – October 2026 | 130 |

The training sample supports initial model development and time-series diagnostics.

The validation sample is used to compare forecasting models, prediction interval methods, and early warning policies.

The test sample is used for formal evaluation of the frozen system. Test results are not used to reselect the final model.

## 8. Data Quality Assurance

The dataset construction process includes checks for:

- Unique monthly observation dates.
- Continuous chronological coverage.
- Correct sample sizes.
- Missing and non-finite observations.
- Positive Brent prices and exchange rates.
- Consistent units of measurement.
- Correct calculation of the target variable.
- Chronological ordering of observations.
- Consistency between historical data and forecast inputs.

Extreme historical observations are retained rather than removed or winsorized.

No full-sample normalization, interpolation, or future-dependent imputation is applied.

## 9. Data Availability and Publication Timing

Monthly observation dates do not necessarily correspond to the dates on which the observations first became publicly available.

Historical first-release dates and historical data vintages have not been fully reconstructed for either Brent prices or USD/KZT exchange rates.

Consequently:

- Observation dates are distinguished from publication dates.
- Local file modification dates are not treated as official publication dates.
- Unverified historical publication dates are not replaced with assumed dates.
- The availability of previous-month observations at each historical forecast origin cannot be fully established.
- Historical revisions cannot be completely ruled out.

A separate release calendar is intended to document available publication-date evidence and identify unresolved information gaps.

The historical evaluation is therefore classified as pseudo-out-of-sample rather than a fully real-time forecasting experiment.

## 10. Data Leakage Prevention

The forecasting pipeline applies chronological sample separation and expanding-window estimation.

For each historical forecast, model estimation uses observations preceding the forecasted month.

Additional safeguards include:

- Lagged explanatory variables in dynamic regression models.
- Historical-only volatility calculations.
- Prediction interval calibration using previous forecast errors.
- Logistic regression scaling fitted within each historical training window.
- Formal model and system selection before test evaluation.
- SHA256 integrity checks for frozen experimental files.

A static review of the six principal forecasting and data-processing scripts found no direct computational use of future observations in the examined forecasting operations.

All 19 files recorded in the frozen system manifest passed the SHA256 integrity verification.

However, some test-period Brent observations had been displayed during earlier source inspection. The test period should therefore not be described as a completely blind holdout.

These safeguards do not eliminate unresolved publication-timing and historical-vintage risks.

## 11. Data Limitations

### 11.1. Proxy Indicator

The target measures currency-adjusted international oil price conditions rather than actual fiscal revenue or realized export prices in Kazakhstan.

### 11.2. Exchange Rate Methodology

Official monthly averages are used for 2016–2025, while weekday-average approximations are used for 2026. This introduces a methodological difference between historical and test-period exchange rate observations.

### 11.3. Historical Data Revisions

The available source files represent collected historical data rather than a complete archive of first-release data vintages.

### 11.4. Limited Test Sample

The final test sample contains only 10 monthly observations. Forecast accuracy comparisons and statistical significance tests should therefore be interpreted cautiously.

### 11.5. Real-Time Availability

A complete historical release calendar has not yet been verified. The retrospective forecasting results do not establish that every input would have been available at the corresponding real-world forecast origin.

## 12. Reproducibility and Data Preservation

Original source files are retained in `data/raw/`.

Processed datasets are stored in `data/processed/`, while data extraction, transformation, forecasting, and evaluation scripts are maintained in `src/`.

Model outputs and diagnostic results are stored in `outputs/monthly_v2/`.

The frozen model selection and system configuration are recorded in:

- `outputs/monthly_v2/point_model_selection.json`
- `outputs/monthly_v2/system_selection.json`

The original annual research documentation is preserved separately to maintain transparency regarding the evolution of the project.

## 13. Related Documentation

- `DATA_V2.md` — dataset construction and data quality.
- `PREREGISTRATION_V2.md` — forecasting methodology and selection protocol.
- `MODEL_CARD_V2.md` — model specifications, intended use, and limitations.
- `RESULTS_V2.md` — validation, test, and robustness results.
- `docs/archive/SOURCES_ANNUAL_V0.md` — archived documentation of the original annual fiscal revenue project.

## 14. References

Federal Reserve Bank of St. Louis. (n.d.). *Crude oil prices: Brent – Europe (MCOILBRENTEU).* FRED. https://fred.stlouisfed.org/series/MCOILBRENTEU

National Bank of Kazakhstan. (n.d.). *Official exchange rates and historical exchange rate statistics.* https://nationalbank.kz/

U.S. Energy Information Administration. (n.d.). *Petroleum and other liquids: Spot prices.* https://www.eia.gov/dnav/pet/pet_pri_spt_s1_m.htm