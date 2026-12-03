# Prospective Forecast Preregistration — January 2027

## 1. Objective

This experiment extends the V2 forecasting system through a genuinely forward-looking evaluation of the currency-adjusted Brent oil price for January 2027.

The forecast must be generated, recorded, and committed to the remote repository before January 1, 2027, Kazakhstan local time.

## 2. Information Set

The estimation dataset consists of 131 monthly observations covering January 2016 through November 2026.

The original frozen V2 dataset contains 130 observations. The additional November observation is obtained from the archived FRED snapshot and the previously established weekday-average USD/KZT methodology.

The original frozen dataset and evaluation outputs must remain unchanged.

## 3. Forecast Horizon

The forecast target is January 2027.

The forecast horizon is two months relative to the last observed month, November 2026.

No realized December 2026 or January 2027 target values may be used during forecast generation.

## 4. Forecasting Models

The previously selected V2 model remains M05_AR1.

The AR(1) model will be estimated using the expanded historical sample and applied recursively to generate December 2026 and January 2027 forecasts.

The following benchmarks will be retained:

- M01_Naive: the November 2026 observed target carried forward to January 2027.
- M02_Seasonal_Naive: the January 2026 observed target used as the January 2027 forecast.

No model reselection is permitted.

## 5. Prediction Intervals

The nominal prediction interval coverage is 80%.

Prediction intervals must be calibrated using historical two-step-ahead forecast errors obtained through expanding-window estimation.

The volatility-adjusted calibration approach will retain the original V2 scaling principle based on the last observed target and the standard deviation of the six most recent monthly log returns, subject to a minimum volatility floor of 0.01.

Only historical forecast errors whose target observations are already available at the forecast origin may enter the calibration sample.

The original one-step-ahead prediction interval quantiles must not be directly reused for the two-step-ahead forecast.

The resulting interval is an extension of the V2 methodology and does not inherit its previously reported one-step-ahead coverage performance.

## 6. Evaluation Metrics

The primary evaluation criterion is asymmetric absolute loss.

Forecast overestimation receives a penalty of twice the absolute error, while underestimation receives a penalty equal to the absolute error.

Additional evaluation metrics include:

- Absolute error.
- Squared error.
- Signed forecast error.
- Prediction interval coverage.
- Prediction interval score.

The selected model must be compared against both benchmarks regardless of the observed outcome.

## 7. Early Warning Policy

The previously frozen W02_Always_Alert policy will be retained without modification.

The original monthly adverse-event and severe-event thresholds remain -5% and -10%, respectively.

The January monthly adverse event will be evaluated relative to the actual December 2026 target once both observations become available.

The cumulative November-to-January change must not be confused with the January month-on-month change.

The Always Alert policy does not demonstrate predictive discrimination.

## 8. Forecast Registration

Before the target period begins, the following information must be recorded:

- Forecast issuance timestamp in UTC.
- Forecast target month.
- Last observed month.
- Forecast horizon.
- Training sample size.
- Model identifiers.
- Point forecasts.
- Prediction interval boundaries.
- Input data hashes.
- Forecast generation code hash.
- Preregistration document hash.

The forecast outputs must be committed and pushed to the remote repository before the target period begins.

Previously registered forecasts must not be overwritten.

## 9. Outcome Evaluation

The January 2027 outcome will be evaluated after the required monthly Brent and USD/KZT observations become available.

The realized target must be constructed using the same methodology established at forecast registration.

The first retrieved outcome snapshot and its retrieval timestamp must be archived.

The forecast must remain unchanged after the actual outcome becomes available.

## 10. Limitations

This experiment uses a two-month forecast horizon, whereas the original V2 validation and test experiments primarily evaluate one-month-ahead forecasts.

Historical release dates and data vintages remain incompletely verified.

A contemporaneously registered forecast can strengthen prospective evaluation but cannot retroactively eliminate historical publication-timing or data-vintage concerns.

A single future observation cannot establish statistical superiority or long-run prediction interval reliability.

## 11. Commitment

The selected model, forecast horizon, benchmark definitions, target construction, evaluation metrics, and registration rules must be retained regardless of the eventual January 2027 outcome.

The results will be reported transparently, including any benchmark outperformance, prediction interval failure, or substantial forecast error.