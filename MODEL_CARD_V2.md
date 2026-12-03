# Model Card — Kazakhstan Oil Price Risk Monitor V2

## 1. Model Overview

| Attribute | Description |
|---|---|
| Project | Kazakhstan Oil Price Risk Monitor |
| Version | V2 |
| Selected forecasting model | Autoregressive Model AR(1) |
| Frequency | Monthly |
| Forecast horizon | One month ahead |
| Target variable | Currency-adjusted Brent oil price |
| Measurement unit | KZT per barrel |
| Historical period | January 2016 – October 2026 |
| Total observations | 130 |
| Implementation | Python, pandas, NumPy, statsmodels, scikit-learn |

## 2. Model Purpose

The purpose of the model is to forecast the monthly value of Brent crude oil expressed in Kazakhstani tenge and assess potential downside risks arising from changes in global oil prices and exchange rates.

The intended user is a fiscal or economic risk analyst who monitors external conditions affecting Kazakhstan's oil-dependent economy.

The model supports monthly monitoring, additional risk assessment, and scenario analysis. It does not directly forecast government revenue, the budget deficit, National Fund inflows, or Kazakhstan's actual oil export prices.

## 3. Target Variable

The target variable is constructed as:

Y(t) = Brent(t) × USD/KZT(t)

Where:

- Brent(t) is the monthly average Brent oil price in USD per barrel.
- USD/KZT(t) is the monthly average exchange rate in KZT per USD.
- Y(t) is the currency-adjusted oil price proxy in KZT per barrel.

The indicator captures the combined effect of international oil prices and exchange rate movements.

It is calculated as the product of two monthly averages rather than the monthly average of daily currency-adjusted oil prices.

## 4. Data Partitioning

| Dataset | Period | Observations |
|---|---|---:|
| Initial training | January 2016 – December 2022 | 84 |
| Validation | January 2023 – December 2025 | 36 |
| Final test | January 2026 – October 2026 | 10 |
| Total | January 2016 – October 2026 | 130 |

The observations are divided chronologically to preserve the temporal structure of the data.

An expanding-window rolling-origin evaluation procedure is applied. At each forecast origin, the model is estimated using only observations preceding the forecast month.

Model selection is performed using the validation period. The selected forecasting specification, prediction interval method, and warning policy are frozen before the formal final test.

## 5. Model Specification

The selected AR(1) model is defined as:

Y(t) = c + φY(t−1) + ε(t)

Where:

- c is the intercept.
- φ is the autoregressive coefficient.
- Y(t−1) is the previous month's observed target value.
- ε(t) is the error term.

The one-step-ahead forecast is calculated using the most recent available observation and the estimated model parameters.

The parameters are re-estimated at each forecast origin using an expanding historical window.

## 6. Candidate Models

Sixteen forecasting specifications were evaluated:

1. Naive
2. Seasonal Naive
3. Simple Exponential Smoothing
4. Holt's Linear Trend
5. AR(1)
6. ARIMA(0,1,0) with Drift
7. ARIMA(1,1,0)
8. ARIMA(0,1,1)
9. Log Random Walk with Drift
10. Log-Difference AR(1)
11. Log-Difference AR(2)
12. Damped Holt
13. Dynamic OLS
14. ARIMAX
15. Component-Based Autoregressive Forecast
16. Mixed Component Forecast

All sixteen models successfully generated forecasts for the 36-month validation period, resulting in 576 validation forecasts.

## 7. Model Selection Criterion

The primary selection criterion is Mean Asymmetric Absolute Loss (MAAL).

Overprediction receives twice the penalty of underprediction because an excessively optimistic oil price forecast may cause an economic analyst to underestimate downside exposure.

For forecast error e(t) = forecast(t) − actual(t):

- If e(t) > 0, loss = 2 × |e(t)|.
- Otherwise, loss = |e(t)|.

MAE, RMSE, and forecast bias are reported as additional performance measures.

The asymmetric loss weights are research assumptions rather than empirically estimated government costs.

## 8. Validation Performance

| Model | MAE | RMSE | MAAL |
|---|---:|---:|---:|
| AR(1) | 1,996.40 | 2,382.15 | 2,964.32 |
| Naive | 2,009.01 | 2,407.64 | 3,094.95 |
| Seasonal Naive | 5,032.98 | 7,507.35 | 9,280.28 |

AR(1) achieved the lowest MAAL among the sixteen candidate models.

Its validation MAAL was approximately 4.22% lower than that of the Naive benchmark.

The model was therefore selected according to the predefined economic loss criterion.

## 9. Final Test Performance

| Model | MAE | RMSE | MAAL |
|---|---:|---:|---:|
| AR(1) | 5,550.62 | 6,923.50 | 6,945.69 |
| Naive | 5,482.59 | 6,849.58 | 7,030.81 |
| Seasonal Naive | 11,036.84 | 12,965.14 | 12,116.85 |

The selected AR(1) model achieved a 1.21% improvement over the Naive benchmark according to MAAL.

However, it performed worse than Naive according to MAE and RMSE.

Statistical testing did not establish a significant MAAL advantage over Naive at the 5% significance level.

Consequently, the results do not demonstrate consistent or statistically established superiority over the benchmark.

No model reselection was performed after the final test.

## 10. Prediction Intervals

Two methods were evaluated for constructing nominal 80% prediction intervals:

- Empirical historical forecast error quantiles.
- Volatility-adjusted historical forecast error quantiles.

The volatility-adjusted method scales historical forecast errors according to recent market volatility.

It was selected using the validation mean interval score.

| Method | Validation coverage | Test coverage | Test mean interval score |
|---|---:|---:|---:|
| Empirical | 86.11% | 40% | 33,380.29 |
| Volatility-adjusted | 88.89% | 80% | 29,959.11 |

The selected method achieved 80% empirical coverage on the final test, compared with 40% for the empirical benchmark.

However, adaptive intervals were substantially wider, and the test sample contained only ten observations. Reliable long-term calibration has not been established.

## 11. Early Warning System

An adverse event is defined as a monthly decline in the target variable of at least 5%.

A severe decline is defined as a decrease of at least 10%.

Seven warning policies were evaluated, including constant policies, point forecast rules, prediction interval rules, and logistic classification methods.

The warning loss function is:

Warning Loss = 3 × False Negatives + False Positives

The Always Alert policy was selected during validation because no alternative achieved a lower warning loss.

On the final test, this policy detected all three adverse events but generated seven false alarms.

The policy does not discriminate between adverse and non-adverse months. It represents a conservative monitoring strategy rather than a successful event prediction model.

Alternative warning methods that performed better on the final test are retained as exploratory findings, not replacements for the frozen policy.

## 12. Econometric Diagnostics

The research includes:

- Augmented Dickey–Fuller tests.
- KPSS stationarity tests.
- Stationarity robustness across 126 specifications.
- Zivot–Andrews tests across 18 specifications.
- ACF and PACF analysis.
- STL seasonal decomposition.
- Rolling volatility analysis.
- Residual autocorrelation tests.
- Jarque–Bera normality tests.
- ARCH tests.
- Coefficient stability analysis.
- Forecast accuracy significance tests.

The diagnostic results indicate substantial persistence and evidence of non-stationarity in the target level.

Although the AR(1) level specification was selected according to forecasting performance, it should not be interpreted as a confirmed stationary structural model.

Residual non-normality, changing volatility, and autocorrelation in the expanded sample remain important limitations.

## 13. Historical Window Comparison

An exploratory comparison was conducted using identical model specifications, data methodology, and test observations.

The only difference was the starting date of the expanding historical window.

| Metric | History from 2021 | History from 2016 |
|---|---:|---:|
| MAE | 5,211.72 | 5,550.62 |
| RMSE | 6,781.39 | 6,923.50 |
| MAAL | 6,242.72 | 6,945.69 |

The longer historical window increased MAAL by approximately 11.26%.

This suggests that expanding the historical sample does not necessarily improve forecasting performance under changing market conditions.

Because the comparison was conducted after the final test results became available, it is classified as exploratory and does not justify retrospective model reselection.

## 14. Final Forecast

Using all 130 observations available in the fixed dataset, the selected model generated the following one-step-ahead forecast:

| Indicator | Value |
|---|---:|
| Last observed month | October 2026 |
| Forecast month | November 2026 |
| Last observed value | 55,848.15 KZT/barrel |
| AR(1) forecast | 55,209.33 KZT/barrel |
| Forecast monthly change | −1.14% |
| Lower 80% prediction bound | 46,154.57 KZT/barrel |
| Upper 80% prediction bound | 68,140.41 KZT/barrel |
| Point forecast risk | Low |
| Downside risk | High |
| Warning policy | Always Alert |

The point forecast indicates a relatively small expected decline. However, the lower prediction bound represents a decline of approximately 17.36%, suggesting substantial downside uncertainty.

The recommended analytical response is additional monitoring and preparation of adverse economic scenarios.

This forecast is relative to the fixed dataset endpoint and is not presented as a current live forecast.

## 15. Limitations

- The target is a constructed oil price proxy, not an official fiscal indicator.
- The final test contains only ten monthly observations.
- Published historical exchange-rate averages and approximated 2026 monthly averages use different aggregation methodologies.
- Historical publication dates and data revisions have not been fully verified.
- The evaluation is pseudo-out-of-sample rather than a fully documented real-time forecasting experiment.
- Some test-period source values were visible during data preparation.
- Statistical superiority over the Naive benchmark has not been established.
- The selected warning policy does not provide event discrimination.
- The prediction interval does not guarantee future coverage.
- The model does not establish causal relationships between oil prices and fiscal outcomes.

## 16. Reproducibility and Governance

The forecasting model, interval method, warning policy, and associated validation results are recorded in the frozen system selection file.

SHA-256 hashes are used to verify the integrity of nineteen files associated with the frozen forecasting system.

The final forecast script successfully verified all nineteen recorded hashes.

Key supporting files include:

- `PREREGISTRATION_V2.md`
- `src/monthly_v2_models.py`
- `src/monthly_v2_backtest.py`
- `src/monthly_v2_intervals.py`
- `src/monthly_v2_early_warning.py`
- `src/monthly_v2_test.py`
- `src/monthly_v2_statistical_robustness.py`
- `src/monthly_v2_residual_diagnostics.py`
- `src/monthly_v2_version_comparison.py`
- `src/monthly_v2_final_forecast.py`
- `outputs/monthly_v2/system_selection.json`
- `outputs/monthly_v2/validation_model_ranking.csv`
- `outputs/monthly_v2/test_metrics.csv`
- `outputs/monthly_v2/test_interval_metrics.csv`
- `outputs/monthly_v2/test_warning_metrics.csv`
- `outputs/monthly_v2/final_forecasts.csv`

## 17. Development Status

The core V2 econometric backend, forecasting experiments, model selection, final test, robustness checks, and final forecast have been completed locally.

The remaining development tasks include repository publication, documentation finalization, source verification, artifact integration, update pipeline testing, and adaptation of the Streamlit interface.

The current model should be considered a research prototype for economic risk monitoring rather than a production-ready fiscal forecasting system.
