# Pre-registration — Version 2

## 1. Research Objective

The objective of Version 2 is to improve the forecasting accuracy and early warning capabilities of the Kazakhstan Oil Price Risk Monitor through an expanded historical dataset, additional forecasting models, and improved uncertainty estimation.

## 2. Target Variable

The target variable is the monthly currency-adjusted Brent oil price:

Y(t) = Brent(t) × USD/KZT(t)

The target is measured in KZT per barrel. It represents a proxy for external oil-price conditions relevant to Kazakhstan and does not directly measure government oil revenues, export revenues, or fiscal dependence.

## 3. Dataset and Sample Division

The dataset contains 130 monthly observations from January 2016 to October 2026.

- Training: January 2016 – December 2022 (84 observations).
- Validation: January 2023 – December 2025 (36 observations).
- Test: January 2026 – October 2026 (10 observations).

Brent prices are obtained from the FRED MCOILBRENTEU series. Exchange rates for 2016–2025 are obtained from published monthly exchange rate tables. Exchange rates for 2026 are approximated using weekday averages of daily official exchange rates.

The weekday aggregation method was selected using historical comparisons for 2021–2025, achieving an MAE of 0.165166 KZT/USD against published monthly averages.

## 4. Preliminary Diagnostics

Training-period diagnostics include:

- ADF and KPSS stationarity tests.
- Stationarity robustness across 126 specifications.
- Zivot–Andrews tests across 18 specifications.
- ACF and PACF analysis.
- STL seasonal decomposition.
- Rolling volatility analysis.
- Identification of extreme monthly changes.

The results support considering first differences and logarithmic differences. All economically plausible extreme observations are retained.

## 5. Candidate Models

The candidate set includes:

1. M01 — Naive.
2. M02 — Seasonal Naive.
3. M03 — Simple Exponential Smoothing.
4. M04 — Holt.
5. M05 — AR(1) in Levels.
6. M06 — ARIMA(0,1,0) with Drift.
7. M07 — ARIMA(1,1,0).
8. M08 — ARIMA(0,1,1).
9. M09 — Log Random Walk with Drift.
10. M10 — AR(1) on Log Differences.
11. M11 — AR(2) on Log Differences.
12. M12 — Damped Holt.
13. M13 — Dynamic OLS with Lagged Drivers.
14. M14 — ARIMAX with Lagged Drivers.
15. M15 — Component-based AR Forecast.
16. M16 — Component-based Mixed Forecast.

Exact model equations, lag orders, estimation settings, and transformation rules must be documented and frozen before validation backtesting.

## 6. Forecasting Protocol

The primary forecast horizon is one month.

Models will be evaluated using expanding-window rolling-origin forecasting. At each forecast origin, only observations preceding the forecast month may be used.

Future realized explanatory variables must not be used. Component-based models must independently forecast the relevant components before constructing the target forecast.

The validation period will be used for model comparison and selection. The test period will not be used for model selection or hyperparameter tuning.

## 7. Evaluation Metrics

The primary selection metric is Mean Asymmetric Absolute Loss (MAAL).

For forecast error e = forecast − actual:

- Overprediction: loss = 2 × |e|.
- Underprediction: loss = |e|.

Secondary metrics include MAE, RMSE, forecast bias, and benchmark-relative improvement.

Sensitivity analysis will examine overprediction weights of 1, 2, and 3.

## 8. Model Selection

Eligible models must produce valid, finite, positive forecasts for every validation month.

Models will be ranked by validation MAAL. Ties will be resolved using MAE, RMSE, and a predefined model simplicity ordering.

If no candidate improves upon the best eligible benchmark, the benchmark will be retained.

The selected model and relevant file hashes will be frozen before test evaluation. Model reselection based on test results is prohibited.

## 9. Prediction Intervals

The primary nominal prediction interval coverage is 80%.

Historical forecast-error quantiles will provide the baseline interval method. A volatility-adjusted interval method will also be considered.

Interval construction and calibration must use only information available before each forecast origin.

Evaluation will include empirical coverage, interval width, and interval score.

Exact interval specifications and selection rules must be frozen before validation comparison.

## 10. Early Warning System

Risk classifications are based on monthly percentage changes:

- LOW: change greater than −5%.
- MODERATE: change greater than −10% and less than or equal to −5%.
- HIGH: change less than or equal to −10%.

Point forecasts, downside intervals, and a separate probability-based risk model may be compared.

Risk evaluation will include recall, precision, F1-score, balanced accuracy, false alarms, and missed adverse events.

Risk-model specifications, alert costs, probability thresholds, and eligibility requirements must be finalized before validation evaluation.

## 11. Limitations

The test period contains only ten observations, limiting statistical power.

Some 2026 Brent observations were previously displayed during source inspection. Therefore, the test period cannot be described as a completely blind holdout.

Exchange rates for 2026 are calculated approximations rather than published monthly averages.

Historical release dates and data revisions have not been fully verified. The evaluation should therefore be described as pseudo-out-of-sample rather than a fully real-time forecasting experiment.

Version 1 results will remain unchanged. Comparisons between versions must distinguish methodological improvements from differences in datasets and evaluation periods.

## 12. Reproducibility

Version 2 is developed in a separate Git branch.

Raw source files, data processing scripts, model implementations, evaluation outputs, and frozen selection records must be preserved.

All reported numerical results must be traceable to generated analytical outputs.
## 13. Final Model Specifications

All candidate models are implemented in `src/monthly_v2_models.py`.

M01–M09 retain the forecasting specifications used in Version 1.

The additional models are defined as follows:

- M10: AR(1) with an intercept on target log differences.
- M11: AR(2) with an intercept on target log differences.
- M12: Holt exponential smoothing with an estimated damped trend.
- M13: OLS regression of target log differences on one-month-lagged Brent and USD/KZT log differences, including an intercept.
- M14: Regression on one-month-lagged Brent and USD/KZT log differences with ARIMA(1,0,0) errors and a constant.
- M15: Separate AR(2) models with intercepts on Brent and USD/KZT log differences. Component forecasts are multiplied to construct the target forecast.
- M16: AR(2) with an intercept on Brent log differences and a naive forecast for USD/KZT. Component forecasts are multiplied.

All log-difference forecasts are transformed back into price levels without an additional bias correction.

All models are re-estimated at each forecast origin using an expanding historical window.

Non-finite forecasts, non-positive forecasts, estimation failures, and optimization convergence failures are recorded. Models with incomplete validation forecasts are ineligible for selection.

The predefined simplicity ordering for exact metric ties is:

M01, M02, M03, M09, M06, M05, M10, M04, M12, M11, M07, M08, M13, M16, M15, M14.

## 14. Prediction Interval Specifications

Two interval methods will be compared at the nominal 80% coverage level.

Method A uses empirical 10th and 90th percentiles of historical one-step