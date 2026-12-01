# Monthly Econometric Diagnostics

## 1. Target Variable

The target variable represents the currency-adjusted international oil price:

Yₜ = Brentₜ × USDKZTₜ

The indicator is expressed in KZT per barrel and serves as a proxy for external oil-price conditions relevant to Kazakhstan. It does not directly measure government oil revenues or actual domestic export prices.

## 2. Dataset and Sample Design

The dataset contains 60 monthly observations from January 2021 to December 2025.

- Training set: January 2021 – December 2023 (36 observations).
- Validation set: January 2024 – December 2024 (12 observations).
- Test set: January 2025 – December 2025 (12 observations).

All preliminary target diagnostics were conducted exclusively on the training sample.

## 3. Data Quality

The dataset contains no missing target values, duplicate months, or missing monthly periods. Brent prices and exchange rates are strictly positive.

The first monthly percentage change is undefined because the preceding month's observation is unavailable.

## 4. Descriptive Statistics

The average currency-adjusted oil price during the training period was 38,071.94 KZT per barrel, with a standard deviation of 8,163.04 KZT.

The minimum and maximum values were 23,021.83 and 58,595.62 KZT per barrel, respectively.

Monthly percentage changes averaged 1.78%, with a standard deviation of 10.74%. The largest monthly decline was 19.08%, while the largest increase was 38.41%.

## 5. Stationarity Analysis

ADF and KPSS tests were applied to four transformations:

| Transformation | ADF p-value | KPSS p-value |
|---|---:|---:|
| Level | 0.192129 | >0.10 |
| First Difference | <0.000001 | >0.10 |
| Log Level | 0.121746 | 0.081350 |
| Log Difference | 0.000001 | >0.10 |

The results for the original and logarithmic levels remain inconclusive.

However, both first differences and log differences demonstrate consistent evidence supporting stationarity.

The KPSS test used a fixed bandwidth of three lags.

## 6. Stationarity Robustness

KPSS robustness checks were conducted using lag specifications from one to six.

The conclusions for the level and log-level series were sensitive to lag selection. In contrast, neither first differences nor log differences rejected the stationarity null hypothesis under any of the six lag specifications.

These results support retaining differenced transformations as forecasting candidates.

## 7. Outlier Analysis

Potential outliers were identified using the 1.5 × IQR criterion applied to monthly percentage changes.

The lower and upper thresholds were −25.2609% and +26.9561%, respectively.

One potential outlier was identified in March 2022, when the currency-adjusted oil price increased by 38.4141%.

The observation was retained to preserve the historical market dynamics. Independent verification of the underlying source values remains necessary.

## 8. Structural Break Analysis

The Zivot–Andrews test was conducted on the original and logarithmic series using three specifications: intercept break, trend break, and combined intercept and trend break.

| Transformation | Specification | p-value | Candidate break date |
|---|---|---:|---|
| Level | c | 0.689461 | December 2021 |
| Level | t | 0.426384 | April 2022 |
| Level | ct | 0.468066 | January 2022 |
| Log Level | c | 0.643422 | December 2021 |
| Log Level | t | 0.446578 | April 2022 |
| Log Level | ct | 0.531985 | January 2022 |

None of the six specifications rejected the unit root null hypothesis at the 5% significance level.

Although the candidate break dates coincide with a period of elevated market instability, the presence of a structural break could not be statistically established.

## 9. Rolling Volatility

A six-month rolling standard deviation was calculated using monthly percentage changes.

Volatility increased from 4.18% in July 2021 to a maximum of 20.41% in April 2022.

It subsequently declined to 5.81% in December 2022 and reached 9.47% in December 2023.

The results indicate substantial variation in historical market volatility.

## 10. Seasonality Analysis

STL decomposition was performed using a seasonal period of 12 months.

The estimated seasonal strength was 0.021771, indicating a weak seasonal component.

Autocorrelation at lag 12:

- Level: −0.400383.
- First Difference: −0.046786.
- Log Difference: −0.001863.

The available evidence does not support strong annual seasonality. Nevertheless, the seasonal naive model will be retained as a benchmark.

## 11. Autocorrelation Analysis

The original series exhibited strong first-order autocorrelation, with both ACF and PACF values of 0.7987 at lag one.

After differencing, autocorrelation became substantially weaker.

The first-order autocorrelation of log differences was only 0.0150.

These findings suggest that parsimonious forecasting models should be considered alongside more complex alternatives.

## 12. Implications for Forecasting

The preliminary diagnostics support evaluating:

- Naive and seasonal naive benchmarks.
- Exponential smoothing models.
- Autoregressive models.
- Integrated ARIMA models.
- Models based on logarithmic transformations.

Final model selection will be based on validation performance rather than preliminary diagnostic results alone.

The test sample will remain excluded from model selection.

## 13. Limitations

The training sample contains only 36 monthly observations, limiting the statistical power of stationarity and structural break tests.

Only three annual cycles are available for seasonal analysis.

The target variable represents the product of monthly average Brent prices and monthly average exchange rates rather than the monthly average of daily currency-adjusted oil prices.

Historical volatility and statistical associations do not establish causal relationships.

Data publication timing and source availability must be verified before implementing an operational forecasting system.

## 14. Conclusion

The preliminary econometric diagnostics provide a reasonable foundation for forecasting the currency-adjusted oil price.

The results support considering differenced transformations and parsimonious forecasting models. However, predictive usefulness must be established through out-of-sample rolling-origin evaluation against appropriate benchmarks.