# Research Results — Kazakhstan Oil Price Risk Monitor V2

## 1. Executive Summary

This document presents the empirical results of the development and evaluation of the Kazakhstan Oil Price Risk Monitor V2.

The research investigates whether monthly forecasting models and uncertainty assessment methods can support economic risk monitoring through a currency-adjusted oil price indicator.

The project evolved from a small annual fiscal dataset into an extended monthly forecasting system with comprehensive econometric diagnostics, systematic model comparison, adaptive prediction intervals, and cost-sensitive warning policies.

The main achievements include:

- 130 consecutive monthly observations.
- 16 forecasting specifications.
- 576 rolling-origin validation forecasts.
- 126 stationarity test specifications.
- 18 structural break test specifications.
- Two prediction interval methodologies.
- Seven early warning policies.
- Formal final holdout evaluation.
- Statistical significance and robustness analysis.
- Historical window comparison.
- Final one-step-ahead forecasting.
- SHA-256 integrity verification of 19 frozen files.

The results demonstrate that forecasting complexity and larger historical samples do not necessarily guarantee superior predictive performance. The main practical contribution of the system is its combination of point forecasting, uncertainty quantification, and transparent economic risk assessment.

## 2. Research Objectives

The research addresses five main questions:

1. Can statistical forecasting models outperform simple forecasting benchmarks?
2. Does expanding the historical dataset improve forecasting accuracy?
3. Can volatility-adjusted prediction intervals provide better uncertainty assessment?
4. Can early warning methods identify economically adverse monthly movements?
5. How can forecasting results support practical economic risk monitoring?

The research prioritizes out-of-sample performance rather than in-sample goodness of fit.

## 3. Evolution of the Research

### 3.1. Initial Annual Fiscal Model

The original project investigated the relationship between Kazakhstan's oil-sector tax receipts and state-budget income.

The annual dataset covered 2007–2025 and contained 19 observations.

Several econometric approaches were explored, including:

- Ordinary Least Squares.
- First-difference regression.
- Dynamic regression.
- Generalized Least Squares with autoregressive errors.
- Stationarity and residual diagnostics.
- Comparison with a Naive forecasting benchmark.

The annual analysis identified important limitations associated with the small sample size and non-stationarity.

Furthermore, the explanatory first-difference regression did not outperform the Naive benchmark according to held-out RMSE.

The project was therefore redesigned around a monthly forecasting indicator.

### 3.2. Monthly Model V1

The first monthly dataset covered January 2021–December 2025 and contained 60 observations.

The target variable was defined as the monthly Brent oil price multiplied by the USD/KZT exchange rate.

The V1 research included forecasting model comparison, rolling-origin evaluation, prediction intervals, residual diagnostics, statistical robustness checks, and exploratory risk assessment.

Although AR(1) performed well during validation, it did not maintain its advantage over the Naive benchmark during final testing.

### 3.3. Extended Monthly Model V2

V2 expanded the historical dataset to January 2016–October 2026, resulting in 130 observations.

The main improvements included:

- A longer historical sample.
- Greater use of published monthly exchange-rate averages.
- Expanded econometric diagnostics.
- A larger forecasting candidate set.
- Volatility-adjusted prediction intervals.
- Cost-sensitive early warning evaluation.
- Formal integrity verification.
- Controlled historical window comparison.

The V2 research was designed to improve methodological rigor rather than guarantee a favorable forecasting result.

## 4. Dataset and Experimental Design

The target variable is defined as:

Y(t) = Brent(t) × USD/KZT(t)

The target is measured in KZT per barrel and represents a currency-adjusted international oil price proxy.

| Sample | Period | Observations |
|---|---|---:|
| Training | January 2016 – December 2022 | 84 |
| Validation | January 2023 – December 2025 | 36 |
| Final test | January 2026 – October 2026 | 10 |
| Total | January 2016 – October 2026 | 130 |

An expanding-window rolling-origin methodology was implemented.

At each forecast origin, only preceding observations were included in model estimation.

The validation period was used for model selection, while the final test was used to evaluate the frozen forecasting system.

The evaluation is classified as pseudo-out-of-sample because historical publication dates and data vintages have not been fully reconstructed.

## 5. Data Quality and Consistency Results

The final dataset contains 130 consecutive monthly observations with no missing Brent, exchange-rate, or target values.

No duplicate monthly dates or non-positive price observations were identified.

Two exchange-rate aggregation methods were compared against published monthly averages over 60 overlapping observations.

| Metric | Calendar-day average | Weekday average |
|---|---:|---:|
| MAE | 0.299784 | 0.165166 |
| RMSE | 0.516976 | 0.330789 |
| Maximum absolute difference | 2.569355 | 1.489130 |

The weekday method reduced MAE by approximately 44.90%.

Consequently, weekday averages were selected to approximate monthly exchange rates for January–October 2026.

A separate V1/V2 consistency audit produced the following results:

| Variable | Mean absolute percentage difference | Correlation |
|---|---:|---:|
| Brent | 0.000000% | 1.000000 |
| USD/KZT | 0.064207% | 0.999901 |
| Currency-adjusted oil price | 0.064207% | 0.999976 |

The results indicate strong internal consistency between the two monthly dataset versions.

Nevertheless, the consistency audit does not constitute independent verification of external source values.

Supporting evidence:

- `src/monthly_v2_fx_methodology.py`
- `src/monthly_v2_data_audit.py`
- `outputs/monthly_v2/fx_methodology_metrics.csv`

## 6. Preliminary Econometric Diagnostics

### 6.1. Stationarity Analysis

Augmented Dickey–Fuller and KPSS tests were applied to Brent prices, USD/KZT exchange rates, and the constructed target.

Four transformations were examined:

- Original levels.
- First differences.
- Logarithmic levels.
- Logarithmic differences.

Selected initial training-sample results are presented below.

| Variable | Transformation | ADF p-value | KPSS p-value |
|---|---|---:|---:|
| Brent | Level | 0.188465 | 0.010846 |
| Brent | Log level | 0.244050 | 0.021683 |
| USD/KZT | Level | 0.980298 | ≤0.010000 |
| USD/KZT | Log level | 0.956514 | ≤0.010000 |
| Target | Level | 0.571190 | ≤0.010000 |
| Target | Log level | 0.472969 | ≤0.010000 |

The combined results provide evidence of non-stationarity in the level series.

First differences and logarithmic differences produced stronger evidence of stationarity under the initial test specifications.

This motivated the inclusion of differenced, logarithmic, and integrated forecasting models.

However, stationarity results were not used to automatically exclude every level-based forecasting specification.

Forecasting performance was evaluated empirically.

Supporting evidence:

- `src/monthly_v2_stationarity.py`
- `outputs/monthly_v2/stationarity_results.csv`

### 6.2. Stationarity Robustness

A total of 126 alternative stationarity test specifications were evaluated using different lag lengths and deterministic components.

Under constant-only specifications, the target level and logarithmic level consistently produced evidence supporting non-stationarity.

The first-difference and log-difference target transformations produced joint evidence of stationarity in approximately 71.43% of the tested lag specifications.

The results indicate that the main stationarity conclusions are reasonably robust but remain sensitive to test specification.

These percentages describe agreement across test specifications rather than statistical probabilities.

Supporting evidence:

- `src/monthly_v2_stationarity_robustness.py`
- `outputs/monthly_v2/stationarity_robustness.csv`
- `outputs/monthly_v2/stationarity_robustness_summary.csv`

### 6.3. Structural Break Analysis

Zivot–Andrews tests were conducted across 18 specifications involving alternative deterministic components and variable transformations.

None of the specifications rejected the unit-root null hypothesis at the 5% significance level.

The results suggest that allowing for a single endogenous structural break does not eliminate the evidence of non-stationarity.

However, this does not establish that structural breaks are absent.

Supporting evidence:

- `src/monthly_v2_structural_breaks.py`
- `outputs/monthly_v2/structural_break_results.csv`

### 6.4. Autocorrelation Analysis

The target level exhibited substantial persistence.

| Lag | ACF | PACF |
|---|---:|---:|
| 1 | 0.9357 | 0.9357 |
| 2 | 0.8611 | −0.1167 |
| 12 | 0.1853 | 0.0293 |

The strong first-lag relationship motivated the inclusion of autoregressive models.

First differencing substantially reduced the observed persistence.

Logarithmic differences retained some short-run autocorrelation, supporting the evaluation of log-difference autoregressive specifications.

### 6.5. Seasonality Analysis

STL decomposition was applied using a monthly seasonal period of 12.

| Variable | Seasonal strength |
|---|---:|
| Brent | 0.2079 |
| USD/KZT | 0.3144 |
| Target | 0.2226 |

The results indicate relatively limited seasonal strength in the target series.

Seasonal Naive was nevertheless retained as an important monthly forecasting benchmark.

### 6.6. Volatility and Extreme Observations

The training period contained substantial market fluctuations.

| Month | Target monthly change |
|---|---:|
| March 2020 | −37.23% |
| April 2020 | −39.58% |
| May 2020 | +54.06% |
| June 2020 | +31.94% |
| March 2022 | +38.15% |

The maximum six-month rolling standard deviation of monthly percentage changes reached approximately 37.81% in July 2020.

The maximum twelve-month rolling standard deviation reached approximately 26.14% in December 2020.

These observations motivated the development of volatility-adjusted prediction intervals.

Extreme observations were retained because substantial market movements are relevant to the economic risk monitoring objective.

Supporting evidence:

- `src/monthly_v2_timeseries.py`
- `outputs/monthly_v2/acf_pacf_results.csv`
- `outputs/monthly_v2/seasonality_results.csv`
- `outputs/monthly_v2/rolling_volatility.csv`

## 7. Forecasting Model Development

Sixteen forecasting specifications were implemented and evaluated.

| ID | Model | Research motivation |
|---|---|---|
| M01 | Naive | Persistence benchmark |
| M02 | Seasonal Naive | Annual seasonal benchmark |
| M03 | Simple Exponential Smoothing | Adaptive level estimation |
| M04 | Holt | Linear trend extrapolation |
| M05 | AR(1) | Short-run autoregressive persistence |
| M06 | ARIMA(0,1,0) with Drift | Integrated process with drift |
| M07 | ARIMA(1,1,0) | Autoregressive first differences |
| M08 | ARIMA(0,1,1) | Moving-average first differences |
| M09 | Log Random Walk with Drift | Multiplicative growth |
| M10 | Log-Difference AR(1) | Short-run return dynamics |
| M11 | Log-Difference AR(2) | Additional lagged return dynamics |
| M12 | Damped Holt | Moderated trend extrapolation |
| M13 | Dynamic OLS | Lagged external-variable information |
| M14 | ARIMAX | Autoregressive external-variable model |
| M15 | Component AR | Separate Brent and FX forecasts |
| M16 | Component Mixed | Mixed component forecasting methods |

All sixteen specifications passed the initial smoke test.

The validation procedure subsequently generated 576 forecasts without recorded model failures or warnings.

Supporting evidence:

- `src/monthly_v2_models.py`
- `src/monthly_v2_smoke_test.py`
- `src/monthly_v2_backtest.py`
- `outputs/monthly_v2/model_smoke_test.csv`

## 8. Economic Loss Function

The primary model selection metric is Mean Asymmetric Absolute Loss (MAAL).

Forecast error is defined as:

e(t) = forecast(t) − actual(t)

The loss function assigns:

- A weight of 2 to overprediction errors.
- A weight of 1 to underprediction errors.

The economic motivation is that an excessively optimistic oil price forecast may cause a risk analyst to underestimate downside exposure.

MAE and RMSE are reported as complementary conventional accuracy measures.

The asymmetric weights are explicitly defined research assumptions rather than observed financial costs.

## 9. Rolling-Origin Validation Results

All sixteen candidate models were evaluated over the same 36-month validation period.

| Rank | Model | MAE | RMSE | MAAL |
|---:|---|---:|---:|---:|
| 1 | AR(1) | 1,996.40 | 2,382.15 | 2,964.32 |
| 2 | Naive | 2,009.01 | 2,407.64 | 3,094.95 |
| 3 | SES | 2,009.01 | 2,407.64 | 3,094.95 |
| 4 | ARIMA(0,1,1) | 2,014.49 | 2,409.47 | 3,096.00 |
| 5 | ARIMA(1,1,0) | 2,014.52 | 2,410.46 | 3,097.10 |
| 6 | Damped Holt | 2,024.21 | 2,439.28 | 3,196.13 |
| 7 | Holt | 2,027.43 | 2,448.20 | 3,252.45 |
| 8 | ARIMA(0,1,0) with Drift | 2,027.31 | 2,448.30 | 3,253.57 |
| 9 | Log-Difference AR(2) | 2,035.01 | 2,468.09 | 3,332.59 |
| 10 | Component Mixed | 2,102.11 | 2,541.67 | 3,373.53 |
| 11 | Log-Difference AR(1) | 2,089.84 | 2,508.98 | 3,373.99 |
| 12 | Component AR | 2,078.18 | 2,518.22 | 3,395.44 |
| 13 | Log Random Walk with Drift | 2,068.02 | 2,501.26 | 3,410.60 |
| 14 | Dynamic OLS | 2,121.94 | 2,592.42 | 3,411.43 |
| 15 | ARIMAX | 2,177.58 | 2,640.95 | 3,489.77 |
| 16 | Seasonal Naive | 5,032.98 | 7,507.35 | 9,280.28 |

All values in this table have been checked against the machine-generated validation model ranking and rounded to two decimal places.

AR(1) achieved the lowest validation MAAL.

Compared with the Naive benchmark, AR(1) improved:

- MAE by approximately 0.63%.
- RMSE by approximately 1.06%.
- MAAL by approximately 4.22%.

The improvements were modest, but AR(1) satisfied the predefined model selection criterion.

More complex specifications did not produce superior validation performance.

Supporting evidence:

- `outputs/monthly_v2/validation_forecasts_all_models.csv`
- `outputs/monthly_v2/validation_metrics_all_models.csv`
- `outputs/monthly_v2/validation_model_ranking.csv`

## 10. Model Selection and System Governance

AR(1) was selected using the predefined validation MAAL criterion.

The selected point forecasting model was recorded in:

`outputs/monthly_v2/point_model_selection.json`

Following prediction interval and warning policy selection, the complete forecasting system was frozen in:

`outputs/monthly_v2/system_selection.json`

The final frozen system consists of:

| Component | Selected method |
|---|---|
| Point forecasting | AR(1) |
| Prediction interval | Volatility-adjusted empirical interval |
| Warning policy | Always Alert |
| Forecast horizon | One month |
| Estimation strategy | Expanding window |
| Nominal interval coverage | 80% |

SHA-256 hashes were recorded for 19 files associated with the frozen system.

No retrospective model reselection was performed following the formal final test.

## 11. Prediction Interval Development

Two prediction interval methods were evaluated.

The empirical method uses historical forecast error quantiles.

The volatility-adjusted method standardizes historical forecast errors using a scale based on the previous target value and the standard deviation of the six most recent logarithmic returns.

A minimum return volatility of 1% is applied when calculating this scale.

Historical standardized error quantiles are then rescaled using current volatility.

Both methods use the 10th and 90th percentiles to construct nominal 80% prediction intervals.

### Validation Results

| Metric | Empirical | Volatility-adjusted |
|---|---:|---:|
| Nominal coverage | 80% | 80% |
| Observed coverage | 86.11% | 88.89% |
| Covered observations | 31/36 | 32/36 |
| Mean interval width | 7,671.56 | 7,491.04 |
| Mean interval score | 8,328.99 | 8,118.88 |

The volatility-adjusted method reduced the mean interval score by approximately 2.52%.

It was therefore selected according to the predefined interval selection criterion.

Supporting evidence:

- `src/monthly_v2_intervals.py`
- `outputs/monthly_v2/validation_prediction_intervals.csv`
- `outputs/monthly_v2/validation_interval_metrics.csv`

## 12. Early Warning System Development

An adverse event is defined as a monthly target decline of at least 5%.

A severe event is defined as a monthly decline of at least 10%.

Seven warning policies were evaluated.

| ID | Warning policy |
|---|---|
| W01 | Never Alert |
| W02 | Always Alert |
| W03 | Point Forecast Rule |
| W04 | Lower Prediction Bound Rule |
| W05 | Logistic Score ≥ 0.30 |
| W06 | Logistic Score ≥ 0.50 |
| W07 | Logistic Score ≥ 0.70 |

The logistic classifier uses lagged Brent returns, lagged exchange-rate returns, and lagged target volatility.

Class balancing and feature standardization are applied.

The resulting classification scores are not interpreted as calibrated event probabilities.

The warning loss function is defined as:

Warning Loss = 3 × False Negatives + False Positives

Missing an adverse event receives three times the penalty of issuing a false alarm.

### Validation Results

The validation period contained ten adverse events and 26 non-adverse months.

| Warning policy | TP | TN | FP | FN | Total loss |
|---|---:|---:|---:|---:|---:|
| Never Alert | 0 | 26 | 0 | 10 | 30 |
| Always Alert | 10 | 0 | 26 | 0 | 26 |
| Point Forecast | 0 | 26 | 0 | 10 | 30 |
| Lower Bound | 10 | 0 | 26 | 0 | 26 |
| Logistic 0.30 | 10 | 0 | 26 | 0 | 26 |
| Logistic 0.50 | 5 | 10 | 16 | 5 | 31 |
| Logistic 0.70 | 0 | 26 | 0 | 10 | 30 |

No candidate achieved a lower validation warning loss than Always Alert.

The Always Alert policy was selected according to the predefined tie-breaking rule favoring simplicity.

This represents a conservative monitoring policy rather than a successful predictive classifier.

Supporting evidence:

- `src/monthly_v2_early_warning.py`
- `outputs/monthly_v2/validation_warning_metrics.csv`
- `outputs/monthly_v2/validation_warning_ranking.csv`

## 13. Final Reality Check

The frozen forecasting system was evaluated over January–October 2026.

The formal test was conducted after the forecasting specification, interval method, and warning policy had been selected.

At each test origin, models were re-estimated using preceding observations only.

### 13.1. Point Forecast Accuracy

| Model | MAE | RMSE | MAAL | Bias |
|---|---:|---:|---:|---:|
| Naive | 5,482.59 | 6,849.58 | 7,030.81 | −2,386.14 |
| Seasonal Naive | 11,036.84 | 12,965.14 | 12,116.85 | −8,876.81 |
| AR(1) | 5,550.62 | 6,923.50 | 6,945.69 | −2,760.48 |

Relative to the Naive benchmark, AR(1):

- Increased MAE by approximately 1.24%.
- Increased RMSE by approximately 1.08%.
- Reduced MAAL by approximately 1.21%.

The selected model maintained a small advantage under the primary asymmetric loss criterion but did not outperform Naive under conventional accuracy metrics.

The model overpredicted three observations and underpredicted seven observations.

The negative forecast bias indicates a tendency toward underprediction during this particular test period.

### 13.2. Prediction Interval Performance

| Metric | Empirical | Volatility-adjusted |
|---|---:|---:|
| Nominal coverage | 80% | 80% |
| Observed coverage | 40% | 80% |
| Covered observations | 4/10 | 8/10 |
| Below lower bound | 2 | 0 |
| Above upper bound | 4 | 2 |
| Mean interval width | 7,321.50 | 16,991.48 |
| Mean interval score | 33,380.29 | 29,959.11 |

The volatility-adjusted method achieved the nominal coverage level and reduced the mean interval score by approximately 10.25%.

However, its intervals were approximately 2.32 times wider than the empirical intervals.

The results demonstrate the trade-off between interval coverage and precision.

### 13.3. Warning Policy Performance

The final test contained three adverse events and seven non-adverse months.

| Warning policy | TP | TN | FP | FN | Total loss |
|---|---:|---:|---:|---:|---:|
| Never Alert | 0 | 7 | 0 | 3 | 9 |
| Always Alert | 3 | 0 | 7 | 0 | 7 |
| Point Forecast | 0 | 7 | 0 | 3 | 9 |
| Lower Bound | 3 | 1 | 6 | 0 | 6 |
| Logistic 0.30 | 3 | 2 | 5 | 0 | 5 |
| Logistic 0.50 | 2 | 6 | 1 | 1 | 4 |
| Logistic 0.70 | 1 | 7 | 0 | 2 | 6 |

The selected Always Alert policy detected all three adverse events but generated seven false alarms.

The Logistic 0.50 policy achieved the lowest test warning loss of 4.

Nevertheless, the logistic policy was not selected retrospectively because it did not satisfy the validation selection criterion.

Its test performance is retained as an exploratory finding for future research.

### 13.4. Reality Check Conclusion

The final test provides mixed evidence.

The selected AR(1) model offers a small economic-loss advantage but does not consistently outperform the Naive benchmark.

The adaptive prediction interval produced better observed uncertainty coverage at the cost of substantially greater width.

The selected warning policy does not demonstrate predictive discrimination.

These results are reported without retrospective model modification.

Supporting evidence:

- `src/monthly_v2_test.py`
- `outputs/monthly_v2/test_forecasts.csv`
- `outputs/monthly_v2/test_metrics.csv`
- `outputs/monthly_v2/test_loss_sensitivity.csv`
- `outputs/monthly_v2/test_interval_metrics.csv`
- `outputs/monthly_v2/test_warning_metrics.csv`
- `outputs/monthly_v2/test_warning_sensitivity.csv`

## 14. Statistical Robustness

### 14.1. Forecast Accuracy Significance

Diebold–Mariano tests with the Harvey–Leybourne–Newbold small-sample adjustment were conducted using matched final test forecasts.

| Comparison | Loss | p-value |
|---|---|---:|
| AR(1) vs Naive | Absolute error | 0.6473 |
| AR(1) vs Naive | Squared error | 0.5667 |
| AR(1) vs Naive | Asymmetric loss | 0.7035 |
| AR(1) vs Seasonal Naive | Absolute error | 0.0315 |
| AR(1) vs Seasonal Naive | Squared error | 0.0541 |
| AR(1) vs Seasonal Naive | Asymmetric loss | 0.0859 |

No statistically significant advantage over the Naive benchmark was established at the 5% significance level.

The absolute-error comparison against Seasonal Naive produced an unadjusted p-value below 0.05.

However, multiple comparisons were conducted, and no multiplicity adjustment was applied.

The results should therefore be interpreted as exploratory statistical evidence.

### 14.2. Prediction Interval Reliability

Exact binomial tests and Clopper–Pearson confidence intervals were used to assess observed coverage.

| Method | Coverage | Exact p-value | 95% confidence interval |
|---|---:|---:|---|
| Empirical | 40% | 0.0064 | 12.16%–73.76% |
| Volatility-adjusted | 80% | 1.0000 | 44.39%–97.48% |

The empirical interval produced evidence of undercoverage relative to its nominal 80% level under the binomial test assumptions.

The adaptive method did not produce evidence of a coverage discrepancy.

However, its confidence interval is wide because the test contains only ten observations.

The paired interval score comparison produced a p-value of approximately 0.5662, meaning that a statistically significant interval score advantage was not established.

### 14.3. Warning Classification Robustness

Exact McNemar tests were conducted to compare alternative warning classifications with the selected Always Alert policy.

No candidate achieved statistically significant superiority in classification accuracy at the 5% level.

The Logistic 0.50 comparison produced a p-value of approximately 0.125.

The tests evaluate paired classification correctness rather than the asymmetric economic warning loss directly.

The small test sample and possible temporal dependence limit statistical inference.

Supporting evidence:

- `src/monthly_v2_statistical_robustness.py`
- `outputs/monthly_v2/forecast_accuracy_significance.csv`
- `outputs/monthly_v2/prediction_interval_reliability.csv`
- `outputs/monthly_v2/interval_score_significance.csv`
- `outputs/monthly_v2/warning_accuracy_significance.csv`

## 15. Residual Diagnostics and Model Stability

The selected AR(1) specification was estimated across three historical samples.

| Sample | Input observations | Intercept | AR coefficient |
|---|---:|---:|---:|
| Initial training | 84 | 1,497.41 | 0.952714 |
| Pre-test sample | 120 | 1,632.62 | 0.949071 |
| Full sample | 130 | 1,468.94 | 0.962259 |

The effective regression sample is one observation smaller than the input sample because the model uses one lag.

The autoregressive coefficient remained close to one, indicating substantial persistence.

The full-sample coefficient confidence interval includes one, consistent with concerns about level non-stationarity. Conventional coefficient confidence intervals should be interpreted cautiously under potential unit-root conditions.

### Residual Diagnostic Results

| Diagnostic | Training | Pre-test | Full sample |
|---|---:|---:|---:|
| Durbin–Watson | 1.8503 | 1.8654 | 1.6484 |
| Ljung–Box lag 6 p-value | 0.2486 | 0.4688 | 0.0080 |
| Ljung–Box lag 12 p-value | 0.4317 | 0.7097 | 0.0269 |
| ARCH LM lag 6 p-value | 0.0894 | 0.0171 | 0.0609 |

Jarque–Bera tests rejected residual normality across all three samples.

The pre-test sample exhibited evidence of conditional heteroskedasticity under the ARCH test.

The full-sample residuals exhibited statistically significant autocorrelation under the reported Ljung–Box specifications.

These findings indicate that the selected model does not fully capture all aspects of the target's statistical dynamics.

### Forecast Error Stability

| Metric | Validation | Final test |
|---|---:|---:|
| Observations | 36 | 10 |
| Bias | −60.55 | −2,760.48 |
| MAE | 1,996.40 | 5,550.62 |
| RMSE | 2,382.15 | 6,923.50 |
| Error standard deviation | 2,415.16 | 6,692.83 |

Forecast errors increased substantially during the final test.

The results suggest changing forecast difficulty and potentially changing market dynamics, but they do not independently establish a structural break.

Supporting evidence:

- `src/monthly_v2_residual_diagnostics.py`
- `outputs/monthly_v2/ar1_coefficients.csv`
- `outputs/monthly_v2/ar1_residual_diagnostics.csv`
- `outputs/monthly_v2/ar1_expanding_coefficients.csv`
- `outputs/monthly_v2/ar1_forecast_error_diagnostics.csv`

## 16. Controlled Historical Window Comparison

A supplementary experiment investigated whether expanding the historical sample improved forecasting performance.

Both models used:

- The same AR(1) specification.
- The same target construction methodology.
- The same January–October 2026 test observations.
- The same expanding-window estimation procedure.

The only difference was the starting date of the historical window.

| Metric | Naive | History from 2021 | History from 2016 |
|---|---:|---:|---:|
| MAE | 5,482.59 | 5,211.72 | 5,550.62 |
| RMSE | 6,849.58 | 6,781.39 | 6,923.50 |
| MAAL | 7,030.81 | 6,242.72 | 6,945.69 |

The longer historical window increased:

- MAE by approximately 6.50%.
- RMSE by approximately 2.10%.
- MAAL by approximately 11.26%.

The shorter historical window achieved an MAAL improvement of approximately 11.21% relative to Naive.

The extended historical window achieved an improvement of approximately 1.21%.

The findings suggest that older observations may not always improve short-term forecasting performance when market dynamics change.

The comparison uses a V1-style historical window rather than the literal original V1 dataset and forecasting system.

All ten frozen V2 forecasts were successfully reproduced.

Because the comparison was conducted after the final test, it is classified as exploratory.

The selected V2 model was not replaced.

Supporting evidence:

- `src/monthly_v2_version_comparison.py`
- `outputs/monthly_v2/v1_v2_common_period_forecasts.csv`
- `outputs/monthly_v2/v1_v2_common_period_metrics.csv`
- `outputs/monthly_v2/v1_v2_history_expansion_effect.csv`

## 17. Final Forecast and Economic Risk Assessment

The selected forecasting system was applied to all 130 observations available through October 2026.

The prediction interval was calibrated using 94 historical forecast errors.

### Point Forecasts

| Model | November 2026 forecast | Monthly change |
|---|---:|---:|
| AR(1) | 55,209.33 | −1.14% |
| Naive | 55,848.15 | 0.00% |
| Seasonal Naive | 33,349.54 | −40.29% |

All forecast values are measured in KZT per barrel.

### Selected Forecast and Uncertainty

| Indicator | Result |
|---|---:|
| October 2026 observed value | 55,848.15 |
| November 2026 point forecast | 55,209.33 |
| Lower 80% prediction bound | 46,154.57 |
| Upper 80% prediction bound | 68,140.41 |
| Point forecast change | −1.14% |
| Lower-bound change | −17.36% |
| Upper-bound change | +22.01% |

### Risk Classification

The following thresholds are used:

- Low: decline of less than 5%, no change, or an increase.
- Moderate: decline of at least 5% but less than 10%.
- High: decline of at least 10%.

The selected point forecast is classified as Low Risk.

The lower prediction bound is classified as High Downside Risk.

The Always Alert warning policy remains active.

### Economic Interpretation

The point forecast suggests a relatively small monthly decline.

However, the prediction interval indicates substantial uncertainty, including the possibility of a considerably larger adverse movement.

The recommended analytical response is additional monitoring and preparation of adverse economic scenarios.

The warning policy itself does not provide month-specific evidence because it issues an alert at every forecast origin.

The forecast refers to the next month after the fixed dataset endpoint and should not be interpreted as a current live market forecast.

Supporting evidence:

- `src/monthly_v2_final_forecast.py`
- `outputs/monthly_v2/final_forecasts.csv`
- `outputs/monthly_v2/final_forecast.png`
- `outputs/monthly_v2/final_interval_calibration.csv`

## 18. Research Questions and Findings

| Research question | Finding |
|---|---|
| Can statistical models outperform Naive? | AR(1) achieved a small MAAL advantage, but consistent or statistically significant superiority was not established. |
| Does expanding historical data improve forecasts? | No improvement was observed in the controlled common-period experiment. |
| Do adaptive intervals improve uncertainty assessment? | Observed coverage and mean interval score improved, although intervals became substantially wider. |
| Can the warning system identify adverse months? | Predictive discrimination was not demonstrated during validation. |
| Can forecasting support economic decisions? | The combination of point forecasts and downside uncertainty provides a transparent framework for additional monitoring and scenario preparation. |

## 19. Backend Implementation and Reproducibility

The analytical backend was implemented using Python.

The principal libraries include:

- pandas for data processing.
- NumPy for numerical operations.
- statsmodels for econometric estimation and diagnostics.
- scikit-learn for logistic classification.
- SciPy for statistical inference.
- Matplotlib for visualization.
- pdfplumber for extraction of historical exchange-rate tables.

The backend separates:

1. Raw source data.
2. Processed analytical datasets.
3. Econometric diagnostics.
4. Forecasting specifications.
5. Validation and model selection.
6. Prediction interval calibration.
7. Early warning evaluation.
8. Frozen system configuration.
9. Final test evaluation.
10. Forecast generation.
11. Saved analytical outputs.

The final forecast script successfully verified all 19 frozen file hashes.

The common-period experiment reproduced all ten previously generated V2 test forecasts.

These procedures provide evidence of internal computational consistency.

Full clean-environment reproduction and operational monthly update testing remain to be completed.

## 20. Research Limitations

The main limitations are:

1. The target is a constructed oil price proxy rather than an official fiscal revenue measure.
2. The final test period contains only ten observations.
3. The forecasting evaluation is pseudo-out-of-sample rather than a fully blind real-time experiment.
4. Some 2026 source values were visible during data preparation.
5. Historical release dates and data revisions have not been fully verified.
6. The 2026 exchange-rate averages are approximated using weekday observations.
7. AR(1) does not consistently outperform the Naive benchmark.
8. Statistical superiority over Naive has not been established.
9. Residual non-normality and autocorrelation remain present.
10. Adaptive prediction intervals may become excessively wide during volatile periods.
11. The selected warning policy does not discriminate between adverse and non-adverse months.
12. Historical window comparison was conducted after the final test.
13. Statistical robustness tests have limited power and are subject to assumptions concerning temporal dependence.
14. The economic loss weights are research assumptions rather than empirically estimated costs.
15. The final forecast requires updated observations before operational use.

## 21. Overall Conclusion

The Kazakhstan Oil Price Risk Monitor V2 provides a structured econometric framework for forecasting a currency-adjusted oil price indicator and assessing associated downside uncertainty.

The research demonstrates that simple autoregressive models can remain competitive against more complex alternatives. However, the selected AR(1) specification does not establish consistent superiority over a simple persistence benchmark.

The controlled historical window experiment further demonstrates that increasing the amount of historical data does not necessarily improve short-term forecasting performance.

The volatility-adjusted prediction interval produced encouraging final test coverage, although the small sample and substantial interval width require cautious interpretation.

The early warning experiments also demonstrate the difficulty of identifying adverse market movements reliably.

The principal contribution of the project is therefore not a claim of highly accurate oil price prediction. Instead, it is a transparent and reproducible research framework that combines forecasting, uncertainty assessment, economic loss functions, benchmark comparison, and explicit reporting of limitations.

The completed analytical backend provides the foundation for subsequent dashboard integration, operational data updates, and further evaluation using newly available observations.