from pathlib import Path
import pandas as pd
import pdfplumber
import re

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw"
PROCESSED = ROOT / "data/processed"

PROCESSED.mkdir(parents=True, exist_ok=True)

MONTH_INDICES = [
    0, 1, 2,
    4, 5, 6,
    8, 9, 10,
    12, 13, 14
]

records = []

for year in range(2016, 2023):

    path = RAW / f"usd_kzt_annual_avg_{year}.pdf"

    rows = []

    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            for line in (page.extract_text() or "").splitlines():
                if "USD" in line.split():
                    rows.append(line)

    assert len(rows) == 1, f"Unexpected USD rows: {year}"

    values = re.findall(
        r"\d+,\d+",
        rows[0].split("USD", 1)[1]
    )

    values = [
        float(v.replace(",", "."))
        for v in values
    ]

    assert len(values) == 17, f"Invalid structure: {year}"

    monthly = [
        values[i] for i in MONTH_INDICES
    ]

    for month, value in enumerate(monthly, start=1):

        records.append({
            "month": pd.Timestamp(year, month, 1),
            "usdkzt_kzt_per_usd": value,
            "source_file": path.name
        })

    print(
        f"{year}: 12 months extracted | "
        f"Jan={monthly[0]:.2f} | "
        f"Dec={monthly[-1]:.2f}"
    )

df = pd.DataFrame(records)

assert len(df) == 84
assert not df["month"].duplicated().any()
assert not df.isna().any().any()
assert (df["usdkzt_kzt_per_usd"] > 0).all()

assert df["month"].tolist() == list(
    pd.date_range(
        "2016-01-01",
        "2022-12-01",
        freq="MS"
    )
)

output = PROCESSED / "monthly_v2_fx_2016_2022.csv"

df.to_csv(output, index=False)

print("\n=== DATA SUMMARY ===")
print("Observations:", len(df))
print("Start:", df["month"].min())
print("End:", df["month"].max())
print("Missing values:", df.isna().sum().sum())
print("Duplicates:", df["month"].duplicated().sum())
print("Saved:", output.name)