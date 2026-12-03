# Release Calendar and Historical Data Availability — V2

## 1. Purpose

The release calendar documents the distinction between observation periods, source publication dates, file metadata, and historical data availability.

Its primary purpose is to identify and transparently document potential publication-timing and data-vintage leakage risks.

## 2. Calendar Coverage

The release calendar contains 130 monthly observations covering January 2016 through October 2026.

| Sample | Observations |
|---|---:|
| Training | 84 |
| Validation | 36 |
| Test | 10 |
| Total | 130 |

The calendar is stored in `RELEASE_CALENDAR_V2.csv` and generated using `src/monthly_v2_release_calendar.py`.

## 3. Verified Source Metadata

### Brent Crude Oil Price

Source: FRED, series MCOILBRENTEU.

Raw file: `data/raw/MCOILBRENTEU.xlsx`.

The README worksheet provides the following metadata:

- Data updated: November 4, 2026.
- File created: December 1, 2026, at 03:13 CST.
- Frequency: Monthly.
- Seasonal adjustment: Not seasonally adjusted.
- Unit: USD per barrel.

These dates describe the available data snapshot and its export. They do not establish the first publication date of each historical observation.

### Official Monthly USD/KZT Exchange Rates

Source: National Bank of Kazakhstan.

Official monthly average exchange rates are extracted from annual PDF and Excel documents covering 2016–2025.

The 2025 workbook contains the following internal metadata:

- Creation date: December 7, 2000.
- Modification date: January 5, 2026, at 05:12:29.

The creation date predates the observation period and may originate from an inherited spreadsheet template. Neither timestamp is treated as verified publication evidence.

### Daily USD/KZT Exchange Rates

Source: National Bank of Kazakhstan.

The daily exchange rate workbook contains the following metadata:

- Creation date: December 1, 2026, at 14:27:36.
- Modification date: December 1, 2026, at 14:27:36.

The workbook contains daily exchange rate observations used to approximate monthly averages for January–October 2026.

The dates recorded in the observation column are exchange rate reference dates rather than verified first-publication timestamps.

## 4. Availability Verification Status

| Verification category | Status |
|---|---|
| Observation periods | Identified |
| Source files | Identified |
| Brent snapshot metadata | Documented |
| Selected exchange rate file metadata | Documented |
| Historical Brent first-release dates | Unverified |
| Historical USD/KZT first-release dates | Unverified |
| Historical data vintages | Unverified |
| Historical target availability dates | Unverified |

All 130 calendar records currently have the availability status `UNVERIFIED`.

Unknown publication dates are intentionally left blank rather than replaced with assumed dates.

## 5. Implications for Forecast Evaluation

The forecasting scripts use chronological sample separation and historical-only estimation windows.

However, chronological separation alone does not establish that the underlying observations were publicly available at each historical forecast origin.

The following risks remain unresolved:

- Publication delays.
- Historical data revisions.
- Differences between observation dates and availability dates.
- Differences between currently available data and historical first-release vintages.

The historical evaluation is therefore classified as pseudo-out-of-sample rather than a fully real-time forecasting experiment.

## 6. Future Verification Procedure

Historical publication dates should be investigated using official release archives, historical data vintages, and dated source publications.

For Brent, the ALFRED historical data archive may provide relevant vintage information.

For USD/KZT, historical publication records and statistical archives maintained by the National Bank of Kazakhstan should be examined.

A publication date should only be marked as verified when supported by identifiable documentary evidence.

The availability date of the constructed target should account for the availability of both underlying components and the relevant data processing procedure.

## 7. Reproducibility

The current release calendar can be regenerated using:

`python src/monthly_v2_release_calendar.py`

The script generates a structured inventory without modifying the frozen forecasting models, processed dataset, or existing forecast results.

The calendar is a transparency and audit instrument. It does not constitute proof that publication-timing or data-vintage leakage has been eliminated.

## 8. Conclusion

The current release calendar establishes a reproducible record of observation periods, source identification, available metadata, and unresolved historical availability information.

A complete real-time reconstruction remains an outstanding task. Until such verification is completed, all historical forecasting results must retain their pseudo-out-of-sample classification.