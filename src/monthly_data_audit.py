
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

df = pd.read_csv(
    ROOT / "data/processed/monthly_brent_usdkzt_2021_2025.csv"
)

df["month"] = pd.to_datetime(df["month"])
df = df.sort_values("month").reset_index(drop=True)

print("\n=== DATA OVERVIEW ===")
print(df.head())
print("Shape:", df.shape)

print("\n=== MISSING VALUES ===")
print(df.isna().sum())

print("\n=== DUPLICATES ===")
print("Duplicate months:", df["month"].duplicated().sum())

print("\n=== DATE RANGE ===")
print("Start:", df["month"].min())
print("End:", df["month"].max())

expected = pd.date_range(
    "2021-01-01", "2025-12-01", freq="MS"
)

print("Missing months:", len(expected.difference(df["month"])))

columns = [
    "brent_usd_per_barrel",
    "usdkzt_kzt_per_usd"
]

print("\n=== INVALID VALUES ===")
print((df[columns] <= 0).sum())

print("\n=== DAILY COVERAGE ===")
print("Coverage mismatches:",
      (df["usdkzt_daily_observations"] !=
       df["month"].dt.days_in_month).sum())

print("\n=== DESCRIPTIVE STATISTICS ===")
print(df[columns].describe().round(4))
