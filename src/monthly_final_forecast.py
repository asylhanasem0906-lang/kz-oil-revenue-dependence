from pathlib import Path
import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from monthly_models import forecast_model

ROOT = Path(__file__).resolve().parents[1]

DATA = ROOT / "data/processed/monthly_oil_risk_dataset.csv"
OUTPUT = ROOT / "outputs/monthly"

TARGET = "oil_price_kzt_per_barrel"

with open(
    OUTPUT / "model_selection.json",
    encoding="utf-8"
) as f:
    selection = json.load(f)

selected_model = selection["selected_model"]

assert selection["selection_status"] == "frozen"

df = pd.read_csv(DATA)

df["month"] = pd.to_datetime(df["month"])

df = df.sort_values("month").reset_index(drop=True)

assert len(df) == 60
assert df["month"].is_unique
assert np.isfinite(df[TARGET]).all()
assert (df[TARGET] > 0).all()

assert df["month"].tolist() == pd.date_range(
    "2021-01-01",
    "2025-12-01",
    freq="MS"
).tolist()

calibration = pd.read_csv(
    OUTPUT / "final_interval_calibration.csv"
)

test_metrics = pd.read_csv(
    OUTPUT / "test_metrics.csv"
)

interval_metrics = pd.read_csv(
    OUTPUT / "prediction_interval_metrics.csv"
)

history = df[TARGET].to_numpy()

last_actual = float(history[-1])

last_month = df["month"].iloc[-1]

forecast_month = last_month + pd.DateOffset(
    months=1
)

models = list(dict.fromkeys([
    selected_model,
    "M01_Naive",
    "M02_Seasonal_Naive"
]))


def risk_level(change):

    if change <= -10:
        return "HIGH"

    if change <= -5:
        return "MODERATE"

    return "LOW"


def recommendation(risk):

    actions = {
        "LOW": "Continue routine monitoring.",
        "MODERATE": "Review oil-related fiscal assumptions.",
        "HIGH": "Conduct an additional fiscal stress test."
    }

    return actions[risk]


results = []

for model in models:

    forecast = forecast_model(
        model,
        history
    )

    cal = calibration.loc[
        calibration["model"] == model
    ].iloc[0]

    assert int(
        cal["calibration_observations"]
    ) == 24

    lower = forecast + float(
        cal["error_quantile_10"]
    )

    upper = forecast + float(
        cal["error_quantile_90"]
    )

    change = 100 * (
        forecast / last_actual - 1
    )

    lower_change = 100 * (
        lower / last_actual - 1
    )

    upper_change = 100 * (
        upper / last_actual - 1
    )

    risk = risk_level(change)

    downside_risk = risk_level(
        lower_change
    )

    performance = test_metrics.loc[
        test_metrics["model"] == model
    ].iloc[0]

    coverage = interval_metrics.loc[
        interval_metrics["model"] == model
    ].iloc[0]

    results.append({
        "model": model,
        "role": (
            "Selected"
            if model == selected_model
            else "Benchmark"
        ),
        "forecast_origin": last_month,
        "forecast_month": forecast_month,
        "training_observations": len(history),
        "last_actual": last_actual,
        "forecast": forecast,
        "lower_80": lower,
        "upper_80": upper,
        "expected_change_pct": change,
        "lower_change_pct": lower_change,
        "upper_change_pct": upper_change,
        "risk_level": risk,
        "downside_interval_risk": downside_risk,
        "recommendation": recommendation(risk),
        "test_MAAL": float(
            performance["MAAL"]
        ),
        "test_MAAL_improvement_pct": float(
            performance["MAAL_improvement_pct"]
        ),
        "test_interval_coverage_pct": float(
            coverage["empirical_coverage_pct"]
        )
    })

forecasts = pd.DataFrame(results)

forecasts.to_csv(
    OUTPUT / "final_forecasts.csv",
    index=False
)

selected = forecasts.loc[
    forecasts["model"] == selected_model
].iloc[0]

recent = df.tail(24)

fig, ax = plt.subplots(figsize=(12, 5))

ax.plot(
    recent["month"],
    recent[TARGET],
    marker="o",
    markersize=3,
    label="Historical observations"
)

ax.plot(
    [last_month, forecast_month],
    [last_actual, selected["forecast"]],
    linestyle="--",
    marker="o",
    label="AR(1) forecast"
)

ax.vlines(
    forecast_month,
    selected["lower_80"],
    selected["upper_80"],
    linewidth=3,
    alpha=0.6,
    label="80% prediction interval"
)

ax.axvline(
    last_month,
    linestyle=":",
    color="gray"
)

ax.set_title(
    "Kazakhstan Currency-Adjusted Oil Price Forecast"
)

ax.set_ylabel("KZT/barrel")
ax.legend()
ax.grid(alpha=0.2)

fig.autofmt_xdate()
fig.tight_layout()

fig.savefig(
    OUTPUT / "final_forecast.png",
    dpi=150
)

plt.close(fig)

print("\n=== FINAL FORECASTING ===")
print("Selected model:", selected_model)
print("Estimation observations:", len(history))
print("Last observation:", last_month.date())
print("Forecast month:", forecast_month.date())
print("Forecast horizon: 1 month")

print("\n=== FORECAST COMPARISON ===")

print(
    forecasts[[
        "model",
        "forecast",
        "lower_80",
        "upper_80",
        "expected_change_pct",
        "risk_level",
        "downside_interval_risk"
    ]].round(4).to_string(index=False)
)

print("\n=== SELECTED MODEL FORECAST ===")

print(
    "Point forecast:",
    round(selected["forecast"], 2)
)

print(
    "80% prediction interval:",
    round(selected["lower_80"], 2),
    "-",
    round(selected["upper_80"], 2)
)

print(
    "Expected monthly change:",
    round(selected["expected_change_pct"], 4),
    "%"
)

print(
    "Lower-bound change:",
    round(selected["lower_change_pct"], 4),
    "%"
)

print(
    "Upper-bound change:",
    round(selected["upper_change_pct"], 4),
    "%"
)

print("Risk level:", selected["risk_level"])

print(
    "Downside interval risk:",
    selected["downside_interval_risk"]
)

print(
    "Recommendation:",
    selected["recommendation"]
)

print("\n=== REALITY CHECK ===")

print(
    "Test MAAL improvement vs Naive:",
    round(selected["test_MAAL_improvement_pct"], 4),
    "%"
)

print(
    "Empirical interval coverage:",
    selected["test_interval_coverage_pct"],
    "%"
)

if selected["test_MAAL_improvement_pct"] < 0:

    print(
        "CAUTION: Selected model underperformed "
        "the naive benchmark during testing."
    )

print(
    "NOTE: Forecast is relative to the dataset "
    "endpoint, not the current calendar date."
)

print("\nAll final forecasting results saved.")