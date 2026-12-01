# Forecasting Pre-registration

**Project:** Kazakhstan Oil Price Risk Monitor: A Currency-Adjusted Early Warning System

**Version:** 1.0

**Date:** November 26, 2026

**Status:** Registered after preliminary training-sample diagnostics and before forecasting model comparison and backtesting.

## 1. Research Objective

The objective is to evaluate whether statistical forecasting models can improve one-month-ahead forecasts of the currency-adjusted international oil price relative to simple forecasting benchmarks.

The forecasting system is intended to support the identification of potentially adverse external oil-price conditions relevant to fiscal risk monitoring in Kazakhstan.

## 2. Target Variable

The target variable is defined as:

Yₜ = Brentₜ × USDKZTₜ

Where Brent is the monthly average crude oil price in USD per barrel and USDKZT is the monthly average exchange rate in KZT per USD.

The target is measured in KZT per barrel.

It represents a proxy for external oil-price conditions rather than a direct measure of government oil revenues.

## 3. Sample Design

The dataset contains 60 monthly observations covering January 2021 to December 2025.

| Sample | Period | Observations |
|---|---|---:|
| Training | January 2021 – December 2023 | 36 |
| Validation | January 2024 – December 2024 | 12 |
| Test | January 2025 – December 2025 | 12 |

Preliminary econometric diagnostics were conducted exclusively on the training sample.

The test sample will not be used for model selection or hyperparameter tuning.

## 4. Forecast Horizon and Information Set

The forecast horizon is one month.

Only observations available at the forecast origin may be used for model estimation.

The availability of both Brent and exchange rate observations must be verified against their publication schedules before operational forecasting claims are made.

If historical release dates or data vintages cannot be verified, the evaluation will be explicitly described as a pseudo-out-of-sample exercise using the available historical dataset.

Contemporaneous future Brent and USD/KZT values will not be used as forecasting inputs.

## 5. Candidate Models

The following forecasting models are specified before backtesting:

| ID | Model | Specification |
|---|---|---|
| M01 | Naive | Last observed value |
| M02 | Seasonal Naive | Seasonal period of 12 months |
| M03 | Simple Exponential Smoothing | Optimized smoothing parameter |
| M04 | Holt | Additive, non-damped trend |
| M05 | AR(1) | One autoregressive lag with intercept |
| M06 | ARIMA(0,1,0) | With drift |
| M07 | ARIMA(1,1,0) | Without drift |
| M08 | ARIMA(0,1,1) | Without drift |
| M09 | Log Random Walk | With drift |

The log random walk forecast will be calculated by exponentiating the forecasted log level without an additional bias correction.

The candidate set is motivated by preliminary training-sample diagnostics, including stationarity tests, seasonality analysis, and autocorrelation analysis.

## 6. Backtesting Strategy

An expanding-window rolling-origin evaluation will be implemented.

The initial estimation window contains 36 monthly observations.

At each validation origin:

1. Estimate the model using available historical observations.
2. Generate a one-month-ahead forecast.
3. Record the forecast and corresponding realized value.
4. Expand the estimation window when the next observation becomes available.
5. Repeat until the validation period is completed.

All models will be evaluated using identical forecast origins and target observations.

Model parameters will be re-estimated at each forecast origin.

## 7. Evaluation Metrics

Forecast accuracy will be evaluated on the original KZT-per-barrel scale using:

- Mean Absolute Error (MAE).
- Root Mean Squared Error (RMSE).
- Mean Asymmetric Absolute Loss (MAAL).

The asymmetric loss function assigns twice the absolute forecast error to overestimation and the ordinary absolute error to underestimation.

L(y, ŷ) = 2 × |ŷ − y| if ŷ > y.

L(y, ŷ) = |ŷ − y| otherwise.

The 2:1 penalty ratio reflects the assumed higher cost of overlooking adverse oil-price conditions.

Sensitivity analysis will consider penalty ratios of 1:1 and 3:1.

## 8. Model Selection Rule

The primary model selection criterion is the lowest mean asymmetric absolute loss on the validation sample.

MAE will be used as the first tie-breaking criterion, followed by RMSE and model simplicity.

Both naive and seasonal naive benchmarks are eligible for selection.

If alternative models fail to outperform the benchmarks under the primary selection criterion, the best-performing benchmark will be retained.

Models that fail to converge, produce invalid forecasts, or fail to generate forecasts for all required validation origins will be documented and excluded from the primary model selection ranking.

No failed forecasts will be silently removed.

## 9. Final Test Evaluation

After validation-based model selection, the selected model specification will be frozen.

The selected model and both benchmarks will be evaluated on the 2025 test sample using expanding-window rolling-origin forecasting.

Model parameters may be updated using newly available observations, but the selected model specification and evaluation rules will remain unchanged.

Test results will not be used to select a different model.

If the selected model underperforms the benchmarks on the test sample, this result will be reported transparently.

## 10. Prediction Intervals

The system will report an 80% prediction interval.

Prediction intervals will be constructed using historical one-step-ahead forecast errors available before the relevant forecast origin.

For the final test period, the initial calibration sample will consist of validation forecast errors. Calibration may subsequently be expanded using realized test forecast