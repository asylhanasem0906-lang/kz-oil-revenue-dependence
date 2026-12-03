from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

df = pd.read_csv(
    ROOT / "data/processed/monthly_v2_oil_risk_dataset.csv",
    parse_dates=["month"]
)

assert len(df) == 130
assert df["month"].is_unique

records = []

for _, row in df.iterrows():

    month = row["month"]
    year = month.year

    if year <= 2022:
        fx_source = f"usd_kzt_annual_avg_{year}.pdf"
        fx_method = "published_monthly_average"

    elif year <= 2025:
        fx_source = f"usd_kzt_annual_avg_{year}.xlsx"
        fx_method = "published_monthly_average"

    else:
        fx_source = (
            "Официальные (рыночные) курсы валют (1).xlsx"
        )
        fx_method = "weekday_mean"

    fx_modified = ""

    if year == 2025:
        fx_modified = "2026-01-05T05:12:29"

    elif year == 2026:
        fx_modified = "2026-12-01T14:27:36"

    records.append({
        "observation_month": month.strftime("%Y-%m"),
        "observation_period_end": (
            month + pd.offsets.MonthEnd(0)
        ).strftime("%Y-%m-%d"),
        "split": row["split"],
        "brent_source": "MCOILBRENTEU.xlsx",
        "brent_series_id": "MCOILBRENTEU",
        "brent_snapshot_updated": "2026-11-04",
        "brent_snapshot_created": "2026-12-01 03:13 CST",
        "brent_first_release_date": "",
        "brent_release_verified": False,
        "fx_source": fx_source,
        "fx_aggregation_method": fx_method,
        "fx_file_modified_metadata": fx_modified,
        "fx_first_release_date": "",
        "fx_release_verified": False,
        "target_available_date": "",
        "historical_vintage_verified": False,
        "availability_status": "UNVERIFIED",
        "evaluation_type": "pseudo-out-of-sample",
        "notes": (
            "Historical first-release dates and "
            "data vintages have not been verified. "
            "File metadata is not publication evidence."
        )
    })

calendar = pd.DataFrame(records)

assert len(calendar) == 130

output = ROOT / "RELEASE_CALENDAR_V2.csv"

calendar.to_csv(
    output,
    index=False,
    encoding="utf-8-sig"
)

print("=== V2 RELEASE CALENDAR ===")
print("Total observations:", len(calendar))

print("\nSample distribution:")
print(calendar["split"].value_counts())

print("\nAvailability status:")
print(calendar["availability_status"].value_counts())

print("\nFirst observation:")
print(calendar.iloc[0].to_string())

print("\nLast observation:")
print(calendar.iloc[-1].to_string())

print("\nSaved:", output)