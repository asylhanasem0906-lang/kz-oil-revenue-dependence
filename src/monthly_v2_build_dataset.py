from pathlib import Path
import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw"
PROCESSED = ROOT / "data/processed"

brent = pd.read_excel(
    RAW / "MCOILBRENTEU.xlsx",
    sheet_name="Monthly"
)

brent = brent.rename(columns={
    "observation_date": "month",
    "MCOILBRENTEU": "brent_usd_per_barrel"
})

brent["month"] = pd.to_datetime(brent["month"])

brent = brent[
    (brent["month"] >= "2016-01-01") &
    (brent["month"] < "2026-11-01")
].copy()

brent["brent_usd_per_barrel"] = pd.to_numeric(
    brent["brent_usd_per_barrel"],
    errors="raise"
)

assert len(brent) == 130
assert not brent.isna().any().any()
assert not brent["month"].duplicated().any()
assert np.isfinite(brent["brent_usd_per_barrel"]).all()
assert (brent["brent_usd_per_barrel"] > 0).all()

brent["brent_source"] = "FRED_MCOILBRENTEU"

fx = pd.read_csv(
    PROCESSED / "monthly_v2_fx_2016_2026.csv",
    parse_dates=["month"]
)

fx = fx.rename(columns={
    "source_file": "fx_source_file",
    "aggregation_method": "fx_aggregation_method"
})

assert len(fx) == 130
assert not fx["month"].duplicated().any()
assert not fx.isna().any().any()
assert np.isfinite(fx["usdkzt_kzt_per_usd"]).all()
assert (fx["usdkzt_kzt_per_usd"] > 0).all()

df = brent.merge(
    fx,
    on="month",
    how="outer",
    validate="one_to_one",
    indicator=True
)

assert df["_merge"].eq("both").all()

df = df.drop(columns="_merge")
df = df.sort_values("month").reset_index(drop=True)

assert len(df) == 130

assert df["month"].tolist() == list(
    pd.date_range(
        "2016-01-01",
        "2026-10-01",
        freq="MS"
    )
)

df["oil_price_kzt_per_barrel"] = (
    df["brent_usd_per_barrel"] *
    df["usdkzt_kzt_per_usd"]
)

assert np.isfinite(df["oil_price_kzt_per_barrel"]).all()
assert (df["oil_price_kzt_per_barrel"] > 0).all()

df["oil_price_monthly_change_pct"] = (
    df["oil_price_kzt_per_barrel"].pct_change() * 100
)

df["split"] = np.select(
    [
        df["month"] < "2023-01-01",
        df["month"] < "2026-01-01"
    ],
    [
        "train",
        "validation"
    ],
    default="test"
)

assert df["split"].value_counts().to_dict() == {
    "train": 84,
    "validation": 36,
    "test": 10
}

assert df.isna().sum().sum() == 1
assert pd.isna(df.loc[0, "oil_price_monthly_change_pct"])

output = PROCESSED / "monthly_v2_oil_risk_dataset.csv"

df.to_csv(output, index=False)

print("=== V2 DATASET SUMMARY ===")
print("Observations:", len(df))
print("Start:", df["month"].min())
print("End:", df["month"].max())
print("Duplicates:", df["month"].duplicated().sum())

print("\n=== DATA SPLIT ===")
print(df["split"].value_counts().to_string())

print("\n=== TRAINING DATA STATISTICS ===")

columns = [
    "brent_usd_per_barrel",
    "usdkzt_kzt_per_usd",
    "oil_price_kzt_per_barrel",
    "oil_price_monthly_change_pct"
]

train = df[df["split"] == "train"]

print(train[columns].describe().round(2).to_string())

print("\nSaved:", output.name)