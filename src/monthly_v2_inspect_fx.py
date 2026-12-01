from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw"

for year in range(2023, 2026):

    path = RAW / f"usd_kzt_annual_avg_{year}.xlsx"

    print(f"\n=== {year} ===")

    excel = pd.ExcelFile(path)

    print("Sheets:", excel.sheet_names)

    for sheet in excel.sheet_names:

        df = pd.read_excel(
            path,
            sheet_name=sheet,
            header=None
        )

        print("Shape:", df.shape)

        print("\nHEADERS:")
        print(df.head(5).to_string(index=False, header=False))

        mask = df.astype(str).apply(
            lambda col: col.str.strip().eq("USD")
        ).any(axis=1)

        print("\nUSD ROW:")
        print(df[mask].to_string(index=False, header=False))