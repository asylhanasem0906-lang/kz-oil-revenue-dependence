# Kazakhstan Oil Price Risk Monitor — V2

## 1. Project Overview

The Kazakhstan Oil Price Risk Monitor is an economic forecasting and decision-support system developed for the Data Analysis and Economic Forecasting course at KBTU.

The project combines time-series forecasting, econometric diagnostics, benchmark comparison, uncertainty estimation, and economic risk assessment.

Its objective is to support monthly monitoring of external oil price risks affecting Kazakhstan.

## 2. Research Question

Can historical Brent oil prices and USD/KZT exchange rates be used to forecast currency-adjusted oil prices and support economic risk monitoring?

The target indicator is defined as:

**Y(t) = Brent(t) × USD/KZT(t)**

The resulting indicator is expressed in KZT per barrel.

It represents external oil price conditions rather than actual government oil revenues, National Fund inflows, or fiscal dependence.

## 3. Data

| Parameter | Description |
|---|---|
| Frequency | Monthly |
| Historical period | January 2016 – October 2026 |
| Total observations | 130 |
| Training sample | 84 observations |
| Validation sample | 36 observations |
| Test sample | 10 observations |
| Forecast horizon | One month ahead |
| Additional reality check | November 2026 |

### Official Data Sources

- Federal Reserve Economic Data (FRED): https://fred.stlouisfed.org/series/MCOILBRENTEU
- National Bank of Kazakhstan: https://nationalbank.kz/

Published monthly exchange rate averages are used for 2016–2025. The 2026 exchange rate observations are constructed using weekday averages of official daily exchange rates.

Detailed data sources and methodological decisions are documented in SOURCES.md and DATA_V2.md.

## 4. Econometric Methodology

The analytical backend includes:

- Descriptive statistical analysis.
- Augmented Dickey-Fuller and KPSS stationarity tests.
- Stationarity robustness analysis.
- Structural break testing.
- Autocorrelation and partial autocorrelation analysis.
- Seasonal decomposition.
- Rolling volatility analysis.
- Comparison of 16 forecasting specifications.
- Expanding-window rolling-origin backtesting.
- Asymmetric forecasting loss.
- Volatility-adjusted prediction intervals.
- Early warning model evaluation.
- Residual diagnostics and statistical robustness testing.

Model selection was formally frozen before test evaluation.

Historical evaluation is classified as pseudo-out-of-sample because historical first-release dates and data vintages remain incompletely verified.

## 5. Selected Forecasting System

| Component | Selected specification |
|---|---|
| Point forecasting model | AR(1) |
| Primary benchmark | Naive |
| Secondary benchmark | Seasonal Naive |
| Prediction interval | Volatility-adjusted |
| Nominal interval coverage | 80% |
| Warning policy | Always Alert |
| Primary selection metric | Mean Asymmetric Absolute Loss |

Forecast overestimation receives twice the penalty assigned to underestimation.

The selected warning policy reflects conservative risk preferences but does not demonstrate predictive discrimination.

## 6. Main Results

### Validation Performance

The AR(1) model achieved a 4.22% improvement in mean asymmetric absolute loss relative to the ordinary naive benchmark.

### Test Performance

| Model | MAE | RMSE | MAAL |
|---|---:|---:|---:|
| Naive | 5,482.59 | 6,849.58 | 7,030.81 |
| Seasonal Naive | 11,036.84 | 12,965.14 | 12,116.85 |
| AR(1) | 5,550.62 | 6,923.50 | 6,945.69 |

The selected AR(1) model achieved approximately 1.21% lower asymmetric loss than the ordinary naive benchmark during testing.

However, the naive benchmark performed better under MAE and RMSE.

Statistical testing did not establish significant superiority of AR(1) over the ordinary naive benchmark.

### Prediction Intervals

| Method | Test coverage |
|---|---:|
| Empirical | 40% |
| Volatility-adjusted | 80% |

The volatility-adjusted interval covered eight of the ten test observations.

### November 2026 Reality Check

| Indicator | Value |
|---|---:|
| AR(1) forecast | 55,209.33 KZT/barrel |
| Lower interval boundary | 46,154.57 KZT/barrel |
| Upper interval boundary | 68,140.41 KZT/barrel |
| Actual target | 43,124.71 KZT/barrel |
| Actual monthly change | -22.78% |
| Interval coverage | No |
| Best-performing model | Seasonal Naive |

The November observation demonstrates the limitations of the forecasting system during substantial market shocks.

This evaluation is a post-sample new-observation check rather than a verified prospective forecasting experiment.

## 7. Repository Structure

- `data/raw/` — original source files.
- `data/processed/` — processed analytical datasets.
- `src/` — data processing, forecasting, diagnostics, and evaluation scripts.
- `outputs/monthly_v2/` — V2 analytical results, forecasts, visualizations, and evaluation outputs.
- `outputs/monthly_v2/artifact.json` — unified V2 results artifact.
- `model/` — legacy model artifacts.
- `app.py` — existing Streamlit application.
- `requirements.txt` — Python dependencies.

## 8. Installation

Clone the repository and switch to the V2 development branch after it has been published to GitHub.

```bash
git clone https://github.com/asylhanasem0906-lang/kz-oil-revenue-dependence.git
cd kz-oil-revenue-dependence
git checkout model-improvement-v2
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate the environment on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## 9. Backend Artifact

The unified V2 artifact is located at:

`outputs/monthly_v2/artifact.json`

It contains:

- Historical economic data.
- Selected forecasting specifications.
- Validation and test results.
- Prediction intervals.
- Warning system performance.
- Econometric diagnostics.
- Statistical robustness results.
- Version comparison results.
- November reality check.
- Methodological limitations.
- Source file SHA256 hashes.

To regenerate the artifact from existing analytical outputs:

```bash
python src/monthly_v2_build_artifact.py
```

Artifact generation is separated from model estimation.

The artifact can be consumed by the frontend without retraining forecasting models during normal application use.

## 10. Application and Development Status

The existing Streamlit application can be launched using:

```bash
streamlit run app.py
```

The current application represents the legacy project implementation.

The V2 analytical backend and unified artifact have been developed separately. Integration of the V2 artifact into the application remains a frontend development task.

The main branch should remain unchanged until the updated application has been integrated and tested.

## 11. Documentation

| Document | Purpose |
|---|---|
| DECISION_MEMO_V2.md | Practical decision context |
| DATA_V2.md | Dataset and processing methodology |
| SOURCES.md | Official data sources |
| PREREGISTRATION_V2.md | Experimental methodology |
| MODEL_CARD_V2.md | Model specification and limitations |
| RESULTS_V2.md | Analytical findings |
| RELEASE_CALENDAR_V2.md | Data availability limitations |
| RELEASE_CALENDAR_V2.csv | Historical release calendar |
| FORECAST_LEDGER_V2.md | Forecast recording methodology |
| ledger.csv | Historical forecast records |
| REALITY_CHECK_V2.md | November 2026 evaluation |
| AI_USE.md | AI assistance disclosure |

## 12. Reproducibility and Research Integrity

The project preserves original data sources, analytical scripts, model selection records, and evaluation outputs.

The frozen V2 system includes SHA256 hashes for 19 files.

Historical forecasts are evaluated using expanding historical estimation windows.

No model reselection was performed following formal test evaluation.

Historical release timing and data vintages have not been fully reconstructed. Therefore, the project does not claim that all potential forms of data leakage have been eliminated.

## 13. Limitations

- The target is a proxy for external oil price conditions rather than direct fiscal revenues.
- The final test sample contains only ten observations.
- Historical release dates and data vintages remain incompletely verified.
- The selected model does not consistently outperform the naive benchmark.
- Prediction intervals may fail during extreme market shocks.
- The selected warning policy does not demonstrate predictive discrimination.
- The November reality check is not a verified prospective forecast.
- The January 2027 prospective experiment has been deferred.

## 14. Future Development

- Complete V2 frontend integration.
- Improve the automated data update workflow.
- Conduct prospective forecast evaluation.
- Improve historical release-date documentation.
- Investigate alternative risk warning methods using additional observations.

## 15. Academic Use

This project was developed for educational and research purposes.

The forecasting system is intended to support economic monitoring and analytical decision-making rather than provide automatic fiscal policy recommendations.

AI-assisted development is disclosed in AI_USE.md.