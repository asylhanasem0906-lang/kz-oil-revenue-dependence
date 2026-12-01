from pathlib import Path
import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parents[1]

INPUT = ROOT / "data/processed/monthly_brent_usdkzt_2021_2025.csv"
OUTPUT = ROOT / "data/processed/monthly_oil_risk_dataset.csv"

df = pd.read_csv(INPUT)

df["month"] = pd.to_datetime(df["month"])
df = df.sort_values("month").reset_index(drop=True)

columns = [
    "brent_usd_per_barrel",
    "usdkzt_kzt_per_usd"
]

expected = pd.date_range(
    "2021-01-01", "2025-12-01", freq="MS"
)

assert len(df) == 60, "Expected 60 observations"
assert not df["month"].duplicated().any(), "Duplicate months"
assert df["month"].tolist() == expected.tolist(), "Invalid date range"
assert np.isfinite(df[columns].to_numpy()).all(), "Invalid values"
assert (df[columns] > 0).all().all(), "Non-positive values"

df["oil_price_kzt_per_barrel"] = (
    df["brent_usd_per_barrel"] *
    df["usdkzt_kzt_per_usd"]
)

df["oil_price_monthly_change_pct"] = (
    df["oil_price_kzt_per_barrel"].pct_change() * 100
)

df["split"] = np.select(
    [
        df["month"].dt.year <= 2023,
        df["month"].dt.year == 2024
    ],
    [
        "train",
        "validation"
    ],
    default="test"
)

OUTPUT.parent.mkdir(parents=True, exist_ok=True)

df.to_csv(OUTPUT, index=False)

train = df[df["split"] == "train"]

print("\n=== TARGET DATASET CREATED ===")
print("Saved to:", OUTPUT)
print("Shape:", df.shape)

print("\n=== FIRST FIVE OBSERVATIONS ===")
print(train[[
    "month",
    "brent_usd_per_barrel",
    "usdkzt_kzt_per_usd",
    "oil_price_kzt_per_barrel",
    "oil_price_monthly_change_pct"
]].head().round(2).to_string(index=False))

print("\n=== DATA SPLIT ===")
print(df.groupby("split").size())

print("\n=== TARGET MISSING VALUES ===")
print(df["oil_price_kzt_per_barrel"].isna().sum())

print("\n=== TRAINING TARGET STATISTICS ===")
print(train["oil_price_kzt_per_barrel"].describe().round(2))

print("\n=== TRAINING MONTHLY CHANGE STATISTICS ===")
print(train["oil_price_monthly_change_pct"].describe().round(2))

print("\nDataset successfully created.")