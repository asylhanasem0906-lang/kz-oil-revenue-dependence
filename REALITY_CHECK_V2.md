# V2 Reality Check — November 2026

## 1. Objective

The purpose of this reality check is to evaluate the previously saved V2 forecasting system against an additional monthly observation outside the original frozen dataset.

The original dataset covers January 2016 through October 2026. The November 2026 observation was subsequently obtained and evaluated without changing the selected forecasting model.

## 2. New Observation

The November 2026 Brent observation was retrieved from the FRED MCOILBRENTEU series on December 4, 2026, as recorded in the project terminal output.

The USD/KZT exchange rate was calculated using the previously established weekday-average methodology.

| Indicator | Value |
|---|---:|
| Brent crude oil price, USD/barrel | 95.66 |
| USD/KZT weekday average | 450.812381 |
| Calendar observations | 30 |
| Weekday observations | 21 |
| Actual currency-adjusted oil price, KZT/barrel | 43,124.71 |
| Monthly percentage change | -22.78% |

The target was calculated as the product of the monthly Brent price and the weekday-average USD/KZT exchange rate.

## 3. Forecast Evaluation

| Model | Forecast | Absolute Error | Asymmetric Loss |
|---|---:|---:|---:|
| M05_AR1 | 55,209.33 | 12,084.62 | 24,169.23 |
| M01_Naive | 55,848.15 | 12,723.44 | 25,446.88 |
| M02_Seasonal_Naive | 33,349.54 | 9,775.18 | 9,775.18 |

The selected AR(1) model reduced absolute forecast error by approximately 5.02% relative to the ordinary naive benchmark.

However, the seasonal naive benchmark achieved the lowest absolute error and asymmetric loss.

The selected model substantially overestimated the actual target value.

## 4. Prediction Interval Evaluation

The previously saved 80% volatility-adjusted prediction interval was:

- Lower bound: 46,154.57 KZT/barrel.
- Upper bound: 68,140.41 KZT/barrel.
- Actual value: 43,124.71 KZT/barrel.

The actual observation fell below the lower prediction interval boundary.

This result demonstrates that the adaptive interval did not fully accommodate the magnitude of the November price decline.

A single additional observation is insufficient to establish the long-run coverage reliability of the prediction interval.

## 5. Early Warning Evaluation

The actual monthly decline of 22.78% exceeded both the adverse-event threshold of 5% and the severe-event threshold of 10%.

The point forecast indicated LOW risk, while the lower prediction interval boundary indicated HIGH downside risk.

The frozen Always Alert policy issued a warning, which corresponded to the observed adverse event.

However, this correct warning does not establish predictive discrimination because the selected policy issues warnings regardless of market conditions.

## 6. Model Selection Integrity

The selected forecasting model, prediction interval methodology, warning policy, and asymmetric loss function were retained without modification.

No model reselection was performed following the November evaluation.

Although the seasonal naive benchmark performed better on this observation, the original model selection remains unchanged.

## 7. Forecast Timing and Data Leakage Limitations

This evaluation is classified as a post-sample new-observation check rather than a verified prospective forecasting experiment.

The November observation was excluded from the original frozen modeling dataset.

However, the saved November forecast was generated after the target month had ended. Its issuance before the first official publication of the November Brent observation has not been independently verified.

Therefore, this evaluation does not eliminate historical publication-timing or data-vintage concerns.

The Brent value was manually recorded from the FRED CSV output. Archiving the original retrieval snapshot remains an additional source-verification task.

## 8. Reproducibility

The evaluation was implemented using:

`src/monthly_v2_reality_check.py`

The following outputs are stored in `outputs/monthly_v2/reality_check_2026_11/`:

- `reality_check_results.csv`
- `reality_check_metadata.json`
- `november_fx_observations.csv`

The evaluation preserves the original forecast results and records source file hashes and evaluation timestamps.

## 9. Conclusion

The November 2026 reality check provides additional evidence of the limitations of the selected AR(1) forecasting system under substantial oil price shocks.

Although AR(1) outperformed the ordinary naive benchmark, it underperformed the seasonal naive benchmark, and its prediction interval failed to cover the observed outcome.

The results support the use of the system as a supplementary risk-monitoring instrument rather than a standalone decision-making mechanism.

A genuinely prospective forecasting experiment remains necessary to provide stronger evidence of real-time forecasting performance.