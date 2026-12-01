# Monthly Brent and USD/KZT dataset (2021–2025)

**Status:** source data + descriptive preparation only. No forecast, regression or diagnosis has been performed.

## Files
- `data/raw/MCOILBRENTEU.xlsx` — original FRED monthly Brent workbook, kept unchanged. Source: https://fred.stlouisfed.org/series/MCOILBRENTEU (downloaded 2026-12-01).
- `data/raw/Официальные (рыночные) курсы валют (1).xlsx` — original National Bank of Kazakhstan daily USD exchange-rate workbook, kept unchanged. Source: https://nationalbank.kz/ru/exchangerates/ezhednevnye-oficialnye-rynochnye-kursy-valyut (downloaded by project team, exact day not independently verified).
- `data/processed/monthly_brent_usdkzt_2021_2025.csv` — 60 complete monthly observations, Jan 2021–Dec 2025.

## Processing
- Brent: FRED series MCOILBRENTEU, monthly mean price, USD per barrel, as published.
- USD/KZT: arithmetic average of **all dated daily official observations** in each calendar month, KZT per USD; weekend/holiday repeated official rates retained. The count of daily source rows is included for auditing. This is a calendar-day average, **not** a trading-day average; it must not be interpreted as a daily market-trading average.
- No interpolation, filling, backcasting, or hand-entered data. Raw workbooks unchanged.
- 2026 observations deliberately excluded from this fixed historical dataset. If 2026 values are later used for forecasting or evaluation, define forecast origin and preserve no-leakage rules.
- These two series do NOT reconstruct the OilTaxNF oil-revenue indicator; no monthly fiscal revenue figures are claimed here.

## Data audit
- 60 complete calendar months in each input (2021–2025).
- Source observations counted for each monthly FX average.
- Beware: official daily quotes can remain unchanged on non-working days.
- Check provenance and publication lag for forecast experiments.

## Suggested repository placement
Copy `data/raw/` into existing repo's `data/raw/`, and `data/processed/monthly_brent_usdkzt_2021_2025.csv` to `data/processed/`. Do not overwrite the existing `master_dataset.csv`; it is a different annual fiscal indicator. Merge this README into `DATA.md` or `SOURCES.md`.
