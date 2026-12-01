from pathlib import Path
import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw"
PROCESSED = ROOT / "data/processed"

MONTH_NAMES = [
    "Январь", "Февраль", "Март",
    "Апрель", "Май", "Июнь",
    "Июль", "Август", "Сентябрь",
    "Октябрь", "Ноябрь", "Декабрь"
]

records = []

for year in range(2023, 2026):

    path = RAW / f"usd_kzt_annual_avg_{year}.xlsx"

    df = pd.read_excel(
        path,
        sheet_name=str(year),
        header=None
    )

    headers = df.iloc[2].astype(str).str.strip()

    usd_rows = df[
        df.iloc[:, 2].astype(str).str.strip().eq("USD")
    ]

    assert len(usd_rows) == 1, f"Invalid USD row: {year}"

    row = usd_rows.iloc[0]

    for month, name in enumerate(MONTH_NAMES, start=1):

        columns = headers[headers.eq(name)].index.tolist()

        assert len(columns) == 1, f"Invalid column: {year} {name}"

        value = float(row.iloc[columns[0]])

        assert np.isfinite(value) and value > 0

        records.append({
            "month": pd.Timestamp(year, month, 1),
            "usdkzt_kzt_per_usd": value,
            "source_file": path.name
        })

    print(f"{year}: 12 months extracted")

df_excel = pd.DataFrame(records)

assert len(df_excel) == 36

df_excel.to_csv(
    PROCESSED / "monthly_v2_fx_2023_2025.csv",
    index=False
)

df_pdf = pd.read_csv(
    PROCESSED / "monthly_v2_fx_2016_2022.csv",
    parse_dates=["month"]
)

df = pd.concat(
    [df_pdf, df_excel],
    ignore_index=True
).sort_values("month").reset_index(drop=True)

assert len(df) == 120
assert not df["month"].duplicated().any()
assert not df.isna().any().any()
assert np.isfinite(df["usdkzt_kzt_per_usd"]).all()
assert (df["usdkzt_kzt_per_usd"] > 0).all()

assert df["month"].tolist() == list(
    pd.date_range(
        "2016-01-01",
        "2025-12-01",
        freq="MS"
    )
)

output = PROCESSED / "monthly_v2_fx_2016_2025.csv"

df.to_csv(output, index=False)

print("\n=== DATA SUMMARY ===")
print("Observations:", len(df))
print("Start:", df["month"].min())
print("End:", df["month"].max())
print("Missing:", df.isna().sum().sum())
print("Duplicates:", df["month"].duplicated().sum())
print("Minimum FX:", df["usdkzt_kzt_per_usd"].min())
print("Maximum FX:", df["usdkzt_kzt_per_usd"].max())

print("\nLast 5 observations:")
print(df.tail().to_string(index=False))

print("\nSaved:", output.name)