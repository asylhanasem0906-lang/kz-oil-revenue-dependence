from pathlib import Path
import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw"
PROCESSED = ROOT / "data/processed"
OUTPUT = ROOT / "outputs/monthly_v2"

OUTPUT.mkdir(parents=True, exist_ok=True)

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

daily = daily.sort_values("Date")

expected_dates = pd.date_range(
    daily["Date"].min(),
    daily["Date"].max(),
    freq="D"
)

missing_dates = expected_dates.difference(daily["Date"])

print("=== DAILY DATA AUDIT ===")
print("Observations:", len(daily))
print("Start:", daily["Date"].min())
print("End:", daily["Date"].max())
print("Missing dates:", len(missing_dates))

assert len(missing_dates) == 0

daily["month"] = (
    daily["Date"].dt.to_period("M").dt.to_timestamp()
)

history = daily[
    daily["Date"] < "2026-01-01"
].copy()

calendar = (
    history.groupby("month")["USD"]
    .mean()
    .rename("calendar_mean")
)

weekdays = (
    history[history["Date"].dt.dayofweek < 5]
    .groupby("month")["USD"]
    .mean()
    .rename("weekday_mean")
)

official = pd.read_csv(
    PROCESSED / "monthly_v2_fx_2016_2025.csv",
    parse_dates=["month"]
)

official = official[
    official["month"] >= "2021-01-01"
][["month", "usdkzt_kzt_per_usd"]]

comparison = official.merge(
    calendar,
    on="month",
    validate="one_to_one"
).merge(
    weekdays,
    on="month",
    validate="one_to_one"
)

assert len(comparison) == 60

metrics = []

for method in ["calendar_mean", "weekday_mean"]:

    error = (
        comparison[method]
        - comparison["usdkzt_kzt_per_usd"]
    )

    comparison[f"{method}_error"] = error

    metrics.append({
        "method": method,
        "observations": len(error),
        "MAE": error.abs().mean(),
        "RMSE": np.sqrt((error ** 2).mean()),
        "bias": error.mean(),
        "max_absolute_error": error.abs().max(),
        "within_0.01_pct": (
            error.abs() <= 0.01
        ).mean() * 100
    })

metrics = pd.DataFrame(metrics)

print("\n=== METHODOLOGY COMPARISON ===")
print(metrics.round(6).to_string(index=False))

print("\n=== LARGEST DISCREPANCIES ===")

for method in ["calendar_mean", "weekday_mean"]:

    col = f"{method}_error"

    largest = comparison.loc[
        comparison[col].abs().nlargest(3).index,
        [
            "month",
            "usdkzt_kzt_per_usd",
            method,
            col
        ]
    ]

    print(f"\n{method}:")
    print(largest.round(4).to_string(index=False))

comparison.to_csv(
    OUTPUT / "fx_methodology_comparison.csv",
    index=False
)

metrics.to_csv(
    OUTPUT / "fx_methodology_metrics.csv",
    index=False
)

print("\nResults saved successfully.")