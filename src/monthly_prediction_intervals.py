from pathlib import Path
import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "outputs/monthly"

with open(
    OUTPUT / "model_selection.json",
    encoding="utf-8"
) as f:
    selection = json.load(f)

selected_model = selection["selected_model"]

validation = pd.read_csv(
    OUTPUT / "validation_forecasts_all_models.csv"
)

test = pd.read_csv(
    OUTPUT / "test_forecasts.csv"
)

for frame in [validation, test]:

    frame["forecast_month"] = pd.to_datetime(
        frame["forecast_month"]
    )

models = list(dict.fromkeys([
    selected_model,
    "M01_Naive",
    "M02_Seasonal_Naive"
]))

results = []
final_calibration = []

for model in models:

    val = validation[
        validation["model"] == model
    ].sort_values("forecast_month")

    tst = test[
        test["model"] == model
    ].sort_values("forecast_month")

    assert len(val) == 12
    assert len(tst) == 12

    assert val["forecast_month"].is_unique
    assert tst["forecast_month"].is_unique

    assert val["forecast_month"].max() < (
        tst["forecast_month"].min()
    )

    calibration_errors = (
        val["actual"] - val["forecast"]
    ).tolist()

    assert np.isfinite(calibration_errors).all()

    for _, row in tst.iterrows():

        forecast = float(row["forecast"])
        actual = float(row["actual"])

        q10, q90 = np.quantile(
            calibration_errors,
            [0.10, 0.90]
        )

        lower = forecast + q10
        upper = forecast + q90

        covered = lower <= actual <= upper

        results.append({
            "model": model,
            "forecast_month": row["forecast_month"],
            "calibration_observations":
                len(calibration_errors),
            "actual": actual,
            "forecast": forecast,
            "lower_80": lower,
            "upper_80": upper,
            "interval_width": upper - lower,
            "covered": covered,
            "below_interval": actual < lower,
            "above_interval": actual > upper
        })

        calibration_errors.append(
            actual - forecast
        )

    q10, q90 = np.quantile(
        calibration_errors,
        [0.10, 0.90]
    )

    final_calibration.append({
        "model": model,
        "calibration_observations":
            len(calibration_errors),
        "error_quantile_10": q10,
        "error_quantile_90": q90
    })

intervals = pd.DataFrame(results)

metrics = []

for model, group in intervals.groupby("model"):

    metrics.append({
        "model": model,
        "observations": len(group),
        "nominal_coverage_pct": 80,
        "empirical_coverage_pct":
            100 * group["covered"].mean(),
        "covered_count": group["covered"].sum(),
        "mean_interval_width":
            group["interval_width"].mean(),
        "below_interval_count":
            group["below_interval"].sum(),
        "above_interval_count":
            group["above_interval"].sum()
    })

metrics = pd.DataFrame(metrics)

calibration = pd.DataFrame(final_calibration)

intervals.to_csv(
    OUTPUT / "test_prediction_intervals.csv",
    index=False
)

metrics.to_csv(
    OUTPUT / "prediction_interval_metrics.csv",
    index=False
)

calibration.to_csv(
    OUTPUT / "final_interval_calibration.csv",
    index=False
)

selected = intervals[
    intervals["model"] == selected_model
].sort_values("forecast_month")

fig, ax = plt.subplots(figsize=(12, 5))

ax.plot(
    selected["forecast_month"],
    selected["actual"],
    marker="o",
    label="Actual"
)

ax.plot(
    selected["forecast_month"],
    selected["forecast"],
    marker="o",
    linestyle="--",
    label="AR(1) forecast"
)

ax.fill_between(
    selected["forecast_month"],
    selected["lower_80"],
    selected["upper_80"],
    alpha=0.20,
    label="80% prediction interval"
)

ax.set_title(
    "AR(1) Forecasts and Prediction Intervals - 2025"
)

ax.set_ylabel("KZT/barrel")
ax.legend()
ax.grid(alpha=0.2)

fig.autofmt_xdate()
fig.tight_layout()

fig.savefig(
    OUTPUT / "ar1_prediction_intervals.png",
    dpi=150
)

plt.close(fig)

print("\n=== PREDICTION INTERVALS ===")
print("Nominal coverage: 80%")
print("Method: Empirical error quantiles")
print("Calibration: Expanding window")

print("\n=== SELECTED MODEL INTERVALS ===")

print(
    selected.round(2).to_string(index=False)
)

print("\n=== INTERVAL COVERAGE METRICS ===")

print(
    metrics.round(4).to_string(index=False)
)

print("\n=== FINAL FORECAST CALIBRATION ===")

print(
    calibration.round(4).to_string(index=False)
)

print("\nAll interval results saved.")