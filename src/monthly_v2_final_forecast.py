from pathlib import Path
import hashlib
import json

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from monthly_v2_models import (
    TARGET,
    forecast_model
)

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "outputs/monthly_v2"

with open(
    OUTPUT / "system_selection.json",
    encoding="utf-8"
) as file:
    selection = json.load(file)

for name, expected in selection[
    "file_hashes_sha256"
].items():

    actual_hash = hashlib.sha256(
        (ROOT / name).read_bytes()
    ).hexdigest()

    if actual_hash != expected:
        raise RuntimeError(
            f"Frozen file changed: {name}"
        )

MODEL = selection["selected_point_model"]
INTERVAL = selection["selected_interval_method"]
WARNING = selection["selected_warning_method"]

assert MODEL == "M05_AR1"
assert INTERVAL == "Volatility_Adjusted"
assert WARNING == "W02_Always_Alert"

df = pd.read_csv(
    ROOT / "data/processed/monthly_v2_oil_risk_dataset.csv",
    parse_dates=["month"]
).sort_values("month").reset_index(drop=True)

assert len(df) == 130

assert df["month"].tolist() == list(
    pd.date_range(
        "2016-01-01",
        "2026-10-01",
        freq="MS"
    )
)

calibration = pd.read_csv(
    OUTPUT / "final_interval_calibration.csv",
    parse_dates=["month"]
)

assert len(calibration) == 94

assert calibration["month"].max() == (
    df["month"].max()
)

assert calibration["month"].tolist() == list(
    pd.date_range(
        "2019-01-01",
        "2026-10-01",
        freq="MS"
    )
)

last_month = df["month"].iloc[-1]

forecast_month = (
    last_month + pd.offsets.MonthBegin(1)
)

previous = float(df[TARGET].iloc[-1])

returns = np.diff(
    np.log(df[TARGET].to_numpy())
)

scale = previous * max(
    np.std(returns[-6:], ddof=1),
    0.01
)

forecast = forecast_model(
    MODEL,
    df
)

low_q, high_q = np.quantile(
    calibration["standardized_error"],
    [0.10, 0.90]
)

lower = max(
    0.0,
    forecast + low_q * scale
)

upper = max(
    0.0,
    forecast + high_q * scale
)

assert lower <= upper

point_change = (
    forecast / previous - 1
) * 100

lower_change = (
    lower / previous - 1
) * 100

upper_change = (
    upper / previous - 1
) * 100


def risk_category(change):

    if change <= -10:
        return "HIGH"

    if change <= -5:
        return "MODERATE"

    return "LOW"


point_risk = risk_category(point_change)
downside_risk = risk_category(lower_change)

results = []

for model in [
    MODEL,
    "M01_Naive",
    "M02_Seasonal_Naive"
]:

    prediction = forecast_model(
        model,
        df
    )

    selected = model == MODEL

    results.append({
        "model": model,
        "role": (
            "Selected"
            if selected
            else "Benchmark"
        ),
        "last_observed_month": last_month,
        "forecast_month": forecast_month,
        "training_observations": len(df),
        "previous_actual": previous,
        "forecast": prediction,
        "forecast_change_pct": (
            prediction / previous - 1
        ) * 100,
        "interval_method": (
            INTERVAL if selected else None
        ),
        "lower_80": (
            lower if selected else np.nan
        ),
        "upper_80": (
            upper if selected else np.nan
        ),
        "lower_change_pct": (
            lower_change if selected else np.nan
        ),
        "upper_change_pct": (
            upper_change if selected else np.nan
        ),
        "point_risk": risk_category(
            (prediction / previous - 1) * 100
        ),
        "downside_risk": (
            downside_risk if selected else None
        ),
        "warning_policy": (
            WARNING if selected else None
        ),
        "warning_alert": (
            1 if selected else np.nan
        )
    })

results = pd.DataFrame(results)

results.to_csv(
    OUTPUT / "final_forecasts.csv",
    index=False
)

fig, ax = plt.subplots(
    figsize=(12, 6)
)

recent = df.tail(24)

ax.plot(
    recent["month"],
    recent[TARGET],
    marker="o",
    markersize=3,
    label="Observed oil price proxy"
)

ax.plot(
    [last_month, forecast_month],
    [previous, forecast],
    linestyle="--",
    marker="o",
    label="AR1 forecast"
)

ax.vlines(
    forecast_month,
    lower,
    upper,
    linewidth=3,
    label="80% adaptive prediction interval"
)

ax.scatter(
    forecast_month,
    [lower],
    marker="_",
    s=120
)

ax.scatter(
    forecast_month,
    [upper],
    marker="_",
    s=120
)

ax.axvline(
    last_month,
    linestyle=":",
    alpha=0.7
)

ax.set_title(
    "Kazakhstan Oil Price Risk Monitor — "
    "November 2026 Forecast"
)

ax.set_ylabel("KZT per barrel")
ax.legend()
ax.grid(alpha=0.25)

fig.autofmt_xdate()
fig.tight_layout()

fig.savefig(
    OUTPUT / "final_forecast.png",
    dpi=200
)

plt.close(fig)

print("=== V2 FINAL FORECAST ===")

print("Frozen files verified:",
      len(selection["file_hashes_sha256"]))

print("Training observations:", len(df))
print("Calibration observations:", len(calibration))

print("Last observed month:",
      last_month.strftime("%Y-%m"))

print("Forecast month:",
      forecast_month.strftime("%Y-%m"))

print("\n=== FORECAST RESULTS ===")

print(
    results[
        [
            "model",
            "role",
            "previous_actual",
            "forecast",
            "forecast_change_pct",
            "lower_80",
            "upper_80",
            "point_risk",
            "downside_risk"
        ]
    ].round(4).to_string(index=False)
)

print("\n=== RISK MONITOR ===")

print("Point forecast risk:", point_risk)
print("Downside risk:", downside_risk)
print("Warning policy:", WARNING)
print("Warning alert: ACTIVE")

print(
    "Warning limitation: Always Alert "
    "does not discriminate between months."
)

print(
    "Recommended action: additional monitoring "
    "under the selected conservative policy."
)

print(
    "Forecast status: one-step-ahead forecast "
    "relative to the dataset endpoint."
)

print("Model reselection: NOT PERFORMED")
print("Results saved successfully.")