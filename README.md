# KAZOIL — Kazakhstan Oil Price Risk Monitor V2

Data Analysis and Economic Forecasting, KBTU. Educational decision-support research for monthly oil-market risk monitoring in Kazakhstan.

**Public interactive website:** https://asylhanasem0906-lang.github.io/kz-oil-revenue-dependence/docs/index.html (reported working on 9 December 2026). If the Pages publishing folder changes to `/docs`, use the project root URL instead.

## Research question and data

Can historical Brent prices and USD/KZT exchange rates support one-month-ahead forecasting and economic risk monitoring? The target is Y(t) = Brent(t) × USD/KZT(t), in KZT/barrel. It is not actual fiscal revenue, National Fund inflows or realized export prices. Archived annual fiscal analysis (2007–2025) is separate from monthly V2.

| Sample | Period | Observations |
|---|---|---:|
| Training | Jan 2016–Dec 2022 | 84 |
| Validation | Jan 2023–Dec 2025 | 36 |
| Test | Jan–Oct 2026 | 10 |
| Total | Jan 2016–Oct 2026 | 130 |

Sources: [FRED Brent](https://fred.stlouisfed.org/series/MCOILBRENTEU) (original provider EIA) and [National Bank of Kazakhstan](https://nationalbank.kz/). Published FX monthly averages for 2016–2025; weekday-based approximation for 2026. EIA and FRED are not independent Brent datasets. A third distinct source and complete annual fiscal provenance require verification. See SOURCES.md and DATA_V2.md.

## Methodology and results

ADF/KPSS stationarity, structural breaks, ACF/PACF, seasonal decomposition, rolling volatility, 16 forecasting specifications, expanding-window rolling-origin evaluation, asymmetric loss, volatility-adjusted intervals, warning policies, residual diagnostics and statistical robustness.

Frozen system: AR(1), Naive and Seasonal Naive benchmarks, 80% volatility-adjusted interval, Always Alert policy. Mean asymmetric absolute loss (MAAL) penalizes overestimation twice as much as underestimation. Warning costs: missed event 3, false alarm 1. Always Alert does not discriminate between months.

Validation MAAL improvement vs Naive: 4.22%.

| Test model | MAE | RMSE | MAAL |
|---|---:|---:|---:|
| Naive | 5482.59 | 6849.58 | 7030.81 |
| Seasonal Naive | 11036.84 | 12965.14 | 12116.85 |
| AR(1) | 5550.62 | 6923.50 | 6945.69 |

AR(1) test MAAL improvement 1.21%; Naive has better MAE/RMSE. Statistical superiority is not established. Test interval coverage: volatility-adjusted 8/10, empirical 4/10.

November 2026 post-sample check: forecast 55,209.33, 80% interval 46,154.57–68,140.41, actual 43,124.71 KZT/barrel, monthly decline 22.78%. Interval missed; Seasonal Naive performed best. Not a verified prospective experiment. No reselection after test or reality check.

## Repository and architecture

- `data/raw/`, `data/processed/`: preserved inputs and analytical datasets.
- `src/`: processing, estimation, diagnostics and evaluation.
- `outputs/monthly_v2/`: frozen V2 results; `artifact.json` is the unified backend artifact.
- `model/`: legacy artifacts; do not overwrite.
- `docs/index.html`, `docs/oil.jpg`, `docs/model/artifact.json`: static KAZOIL website and serving copy.
- `app.py`: legacy Streamlit app, not the public KAZOIL site.
- `.github/workflows/update-website.yml`: manually triggered artifact synchronization workflow, not yet verified.
- `ledger/evidence_ledger.csv`: draft provenance register; open items explicitly identified.
- `tests/acceptance.md`: draft acceptance checklist, not a record of completed tests.

## Run it yourself

```bash
git clone https://github.com/asylhanasem0906-lang/kz-oil-revenue-dependence.git
cd kz-oil-revenue-dependence
git checkout model-improvement-v2
python3 -m http.server 8000 --directory docs
```

Open http://localhost:8000. No model retraining is required to serve the static snapshot.

For backend reproduction (requires Python and dependencies):

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python src/monthly_v2_build_artifact.py
python -m json.tool outputs/monthly_v2/artifact.json > docs/model/artifact.json
```

On Windows PowerShell activate with ` .\.venv\Scripts\Activate.ps1` and use `python` where necessary. The commands above assemble existing outputs and synchronize the website; they do not train on new data. The GitHub workflow attempts the same synchronization, but has not been successfully run. Manual workflow discovery may require the workflow on the default branch. Do not change main without team approval. Full one-command raw-data-to-published-site update remains open. Annual chart values embedded in HTML also require provenance verification and migration to an artifact.

## Documentation

DECISION_MEMO_V2.md, DATA_V2.md, SOURCES.md, PREREGISTRATION_V2.md, MODEL_CARD_V2.md, RESULTS_V2.md, RELEASE_CALENDAR_V2.md/.csv, FORECAST_LEDGER_V2.md, ledger.csv, REALITY_CHECK_V2.md, AI_USE.md. Check CONTRIBUTIONS.md, DECLARATION.md and the required preregistration path with the team.

## Integrity and limitations

Frozen V2 records include SHA256 hashes for 19 files. Historical release timing/vintages are incompletely reconstructed; evaluation is pseudo-out-of-sample. Test sample is only ten months. Extreme shocks can break intervals. January 2027 prospective experiment was deferred. The latest frozen dataset ends October 2026. Do not overwrite frozen data, forecasts or selection when implementing operational updates. Use expert judgment; thresholds are project assumptions, not government policy.

## Remaining work

Complete provenance and dated real decision context, verify the seven story beats, test accessibility and downloads, implement and test a separate operational update pipeline, and prepare the live Update Drill and defence. Team attribution and AI disclosure must reflect actual contributions and verification.
