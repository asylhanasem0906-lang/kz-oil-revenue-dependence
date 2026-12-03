# Forecast Ledger — V2

## 1. Purpose

The forecast ledger provides a centralized and reproducible record of the V2 forecasting experiment. It supports forecast traceability, methodological transparency, reproducibility, and data leakage auditing.

The ledger is stored in `ledger.csv` and generated using `src/monthly_v2_forecast_ledger.py`.

## 2. Ledger Coverage

The ledger contains 609 forecast records.

| Evaluation stage | Forecast records |
|---|---:|
| Validation | 576 |
| Test | 30 |
| Final post-sample forecast | 3 |
| Total | 609 |

The validation records cover 16 forecasting models evaluated over 36 months. The test records cover the frozen selected model and two benchmarks evaluated over 10 months.

The final three records contain forecasts for November 2026 based on observations through October 2026.

## 3. Forecast Traceability

Each record contains a unique forecast identifier, model specification identifier, evaluation stage, forecast month, last observed month, training sample size, forecast horizon, forecast value, and source file.

Where applicable, the ledger also contains:

- Actual observed values.
- Forecast errors.
- Absolute and squared errors.
- Asymmetric forecast loss.
- Prediction intervals.
- Interval coverage indicators.
- Interval scores.
- Risk classifications and warning policy information for the final forecast.

SHA256 hashes identify the source forecast files used when generating the ledger.

## 4. Forecast Timing Classification

The ledger distinguishes between simulated historical forecast origins and actual forecast issuance timestamps.

Historical forecasts are classified as `RETROSPECTIVE_PSEUDO_OOS`.

The November 2026 forecasts are classified as `POST_SAMPLE_FORECAST_NOT_PROSPECTIVE_VERIFIED`.

The simulated origin represents the end of the preceding observation period. It must not be interpreted as evidence that a forecast was actually issued on that date.

Actual issuance timestamps are left blank where independently supported issuance records are unavailable.

## 5. Historical Data Availability

Historical first-release dates and data vintages have not been fully verified.

Consequently, the ledger does not classify any existing forecast as a verified prospective forecast.

The availability limitations are documented separately in `RELEASE_CALENDAR_V2.md` and `RELEASE_CALENDAR_V2.csv`.

## 6. Integrity Checks

The ledger generation script successfully verifies:

- The expected total number of forecast records.
- Unique forecast identifiers.
- Absence of duplicate model-month-stage records.
- Chronological ordering of observed and forecast months.
- Consistency between recorded forecast errors and forecast-minus-actual calculations.
- Availability of actual values for historical evaluation records.
- Absence of actual values for the final post-sample forecasts in the frozen dataset.
- Correct ordering of prediction interval boundaries.

The generated ledger contains 606 forecasts with actual observations and 47 forecasts with prediction intervals.

All implemented integrity checks passed.

## 7. Reproducibility

The ledger can be regenerated using:

`python src/monthly_v2_forecast_ledger.py`

The script consolidates existing forecast outputs without re-estimating models, changing model selection, or modifying frozen forecast results.

## 8. Limitations

The ledger is a retrospective reconstruction of the forecasting experiment rather than a contemporaneous historical issuance log.

Source file hashes establish file identity at ledger generation but do not independently establish historical publication dates or prove the absence of data leakage.

The ledger includes the selected prediction interval method rather than every alternative interval specification. Detailed alternative interval and warning results remain available in the original evaluation files.

A genuinely prospective forecast issuance and subsequent evaluation remain outstanding tasks.

## 9. Conclusion

The forecast ledger establishes a structured and reproducible connection between model outputs, evaluation periods, observed outcomes, and source files.

It improves the auditability of the V2 forecasting system while preserving the distinction between retrospective evaluation and verified prospective forecasting.