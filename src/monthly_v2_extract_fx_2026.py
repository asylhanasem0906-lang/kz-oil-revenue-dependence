from pathlib import Path
import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw"
PROCESSED = ROOT / "data/processed"

path = RAW / "Официальные (рыночные) курсы валют (1).xlsx"

daily = pd.read_excel(path)

daily["Date"] = pd.to_datetime(
    daily["Date"],
    format="%d.%m.%Y",
    errors="raise"
)

daily["USD"] = pd.to_numeric(
    daily["USD"],
    errors="raise"
)

assert not daily["Date"].duplicated().any()
assert not daily.isna().any().any()
assert np.isfinite(daily["USD"]).all()
assert (daily["USD"] > 0).all()
assert (daily["USD_quant"] == 1).all()

daily = daily[
    (daily["Date"] >= "2026-01-01") &
    (daily["Date"] < "2026-11-01")
].copy()

expected = pd.date_range(
    "2026-01-01",
    "2026-10-31",
    freq="D"
)

assert len(expected.difference(daily["Date"])) == 0

daily = daily[
    daily["Date"].dt.dayofweek < 5
].copy()

daily["month"] = (
    daily["Date"].dt.to_period("M").dt.to_timestamp()
)

fx_2026 = daily.groupby("month").agg(
    usdkzt_kzt_per_usd=("USD", "mean"),
    daily_observations=("USD", "count")
).reset_index()

fx_2026["source_file"] = path.name
fx_2026["aggregation_method"] = "weekday_mean"

assert len(fx_2026) == 10
assert not fx_2026.isna().any().any()
assert not fx_2026["month"].duplicated().any()

fx_2026.to_csv(
    PROCESSED / "monthly_v2_fx_2026.csv",
    index=False
)

historical = pd.read_csv(
    PROCESSED / "monthly_v2_fx_2016_2025.csv",
    parse_dates=["month"]
)

historical["aggregation_method"] = (
    "published_monthly_average"
)

combined = pd.concat(
    [
        historical,
        fx_2026.drop(columns="daily_observations")
    ],
    ignore_index=True
).sort_values("month").reset_index(drop=True)

assert len(combined) == 130
assert not combined.isna().any().any()
assert not combined["month"].duplicated().any()

assert combined["month"].tolist() == list(
    pd.date_range(
        "2016-01-01",
        "2026-10-01",
        freq="MS"
    )
)

output = PROCESSED / "monthly_v2_fx_2016_2026.csv"

combined.to_csv(output, index=False)

print("=== FX DATA SUMMARY ===")
print("Total observations:", len(combined))
print("Official monthly observations:", len(historical))
print("Calculated monthly observations:", len(fx_2026))
print("Start:", combined["month"].min())
print("End:", combined["month"].max())
print("Missing:", combined.isna().sum().sum())
print("Duplicates:", combined["month"].duplicated().sum())

print("\nSaved:", output.name)