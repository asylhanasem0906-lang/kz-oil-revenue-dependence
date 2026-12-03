# Decision Memo — Kazakhstan Oil Price Risk Monitor V2

## 1. Decision Context

Kazakhstan's economy is exposed to fluctuations in international oil prices and exchange rates. A decline in Brent crude oil prices may create unfavorable economic conditions, while changes in the USD/KZT exchange rate may partially offset or amplify these effects.

The Kazakhstan Oil Price Risk Monitor is designed to support the systematic monitoring of these external economic risks.

The system forecasts the currency-adjusted Brent oil price rather than actual government oil revenues.

## 2. Target User

The intended user is an economic or fiscal risk analyst responsible for monitoring oil market conditions and identifying potential external risks affecting Kazakhstan.

Potential institutional users include:

- Government economic analysis departments.
- Fiscal planning and risk management teams.
- Economic research institutions.
- Financial and commodity market analysts.

These are intended use cases rather than confirmed institutional partnerships.

## 3. Decision to Be Supported

The system supports a recurring monthly decision regarding the appropriate level of economic risk monitoring.

| Risk level | Expected monthly change | Recommended action |
|---|---|---|
| LOW | Above -5% | Continue routine monitoring |
| MODERATE | Between -10% and -5%, excluding -10% | Conduct additional risk analysis |
| HIGH | -10% or below | Initiate stress testing and scenario analysis |

These thresholds are analytical assumptions established for the project rather than official government policy thresholds.

The point forecast represents the central expected outcome, while the lower prediction interval boundary provides an additional indication of downside risk.

The early warning policy provides a separate binary alert for potential adverse events.

## 4. Decision Frequency and Forecast Horizon

The monitoring decision is made monthly, following the availability of the required Brent and USD/KZT observations.

The primary forecasting horizon is one month ahead.

At each update, the system is intended to incorporate the latest available observations, re-estimate the selected model, and generate an updated forecast and prediction interval.

## 5. Target Indicator

The target indicator is defined as:

Y(t) = Brent(t) × USD/KZT(t)

Where:

- Brent(t) is the monthly average Brent crude oil price in USD per barrel.
- USD/KZT(t) is the monthly average exchange rate expressed in KZT per USD.
- Y(t) is the currency-adjusted Brent oil price in KZT per barrel.

The indicator captures the combined effect of international oil prices and exchange rate movements.

It is a proxy for external oil price conditions and must not be interpreted as a direct estimate of government revenue, National Fund inflows, fiscal dependence, or Kazakhstan's actual realized oil export price.

## 6. Costs of Incorrect Decisions

Forecasting errors have asymmetric economic consequences.

Overestimating the currency-adjusted oil price may create excessive optimism and insufficient preparation for unfavorable economic conditions.

Underestimating the indicator may lead to unnecessary caution, additional monitoring, or conservative planning.

The project therefore assigns a higher penalty to forecast overestimation.

| Forecast error | Relative cost |
|---|---:|
| Overestimation | 2 |
| Underestimation | 1 |

The early warning system applies a separate asymmetric decision cost.

| Warning outcome | Relative cost |
|---|---:|
| Missed adverse event | 3 |
| False alarm | 1 |
| Correct warning | 0 |
| Correct non-warning | 0 |

These cost ratios reflect the project's assumed preference for conservative risk management. They are not empirically estimated monetary costs.

## 7. Selected Forecasting System

The V2 system consists of the following components:

| Component | Selected specification |
|---|---|
| Point forecasting model | M05_AR1 |
| Primary benchmark | M01_Naive |
| Seasonal benchmark | M02_Seasonal_Naive |
| Prediction interval | Volatility_Adjusted |
| Nominal interval coverage | 80% |
| Early warning policy | W02_Always_Alert |
| Primary model selection criterion | Mean Asymmetric Absolute Loss |

The system was selected using validation-period performance before formal test evaluation.

No model reselection was performed following the test or November reality check.

## 8. Evidence Supporting the Decision

The selected AR(1) model achieved a 4.22% improvement in mean asymmetric absolute loss relative to the ordinary naive benchmark during validation.

During the test period, the selected model achieved a smaller improvement of approximately 1.21% under the same asymmetric loss criterion.

However, the ordinary naive benchmark achieved slightly better MAE and RMSE results during testing.

The volatility-adjusted prediction interval achieved empirical coverage of 80% across the ten test observations.

Statistical robustness analysis did not establish significant forecasting superiority over the ordinary naive benchmark.

The selected Always Alert policy does not demonstrate predictive discrimination between adverse and non-adverse months.

These findings support cautious use of the system rather than unconditional reliance on its forecasts.

## 9. November 2026 Reality Check

The additional November 2026 observation demonstrated the limitations of the forecasting system under substantial oil price shocks.

| Indicator | Result |
|---|---:|
| AR(1) forecast | 55,209.33 KZT/barrel |
| Actual target | 43,124.71 KZT/barrel |
| Actual monthly change | -22.78% |
| Prediction interval coverage | False |
| Best-performing model | Seasonal Naive |

The point forecast substantially underestimated the magnitude of the decline, although the downside risk indicator classified the potential risk as HIGH.

The November evaluation is a post-sample new-observation check rather than a verified prospective forecasting experiment.

## 10. Recommended Decision Workflow

1. Obtain the latest available Brent and USD/KZT observations.
2. Validate and update the input dataset.
3. Generate the selected model forecast and benchmark forecasts.
4. Calculate the prediction interval.
5. Assess the central forecast and downside risk.
6. Review the early warning output.
7. Determine whether routine monitoring, additional analysis, or stress testing is appropriate.
8. Record the forecast and subsequently evaluate it against the realized outcome.

The analyst retains responsibility for interpreting the results and making the final decision.

## 11. Limitations and Responsible Use

The system should not be used as an automatic fiscal policy or financial decision-making mechanism.

Its main limitations include:

- The target is an oil price proxy rather than a direct fiscal revenue measure.
- The final test sample contains only ten monthly observations.
- Historical first-release dates and data vintages remain incompletely verified.
- Historical evaluation is classified as pseudo-out-of-sample.
- Forecasting performance deteriorates during substantial market shocks.
- Prediction intervals may fail to cover extreme outcomes.
- The selected warning policy does not provide meaningful event discrimination.
- Statistical superiority over the ordinary naive benchmark has not been established.

A genuinely prospective forecasting experiment remains a potential future extension.

## 12. Final Recommendation

The Kazakhstan Oil Price Risk Monitor should be used as a supplementary economic monitoring and analytical decision-support instrument.

Its primary value lies in combining currency-adjusted oil price forecasts, benchmark comparisons, uncertainty estimates, downside risk assessment, and transparent historical evaluation within a reproducible framework.

Forecasts should be interpreted alongside current economic information, expert judgment, and alternative scenarios.

The system supports informed risk assessment but does not replace professional economic analysis.