from pathlib import Path
import json
import hashlib
import warnings
import numpy as np
import pandas as pd

from monthly_models import forecast_model

ROOT = Path(__file__).resolve().parents[1]

DATA = ROOT / "data/processed/monthly_oil_risk_dataset.csv"
OUTPUT = ROOT / "outputs/monthly"

TARGET = "oil_price_kzt_per_barrel"

SELECTION = OUTPUT / "model_selection.json"

with open(SELECTION, encoding="utf-8") as f:
    selection = json.load(f)

assert selection["selection_status"] == "frozen"
assert selection["test_reselection_allowed"] is False

for filename, expected_hash in selection[
    "file_hashes_sha256"
].items():

    path = ROOT / filename

    actual_hash = hashlib.sha256(
        path.read_bytes()
    ).hexdigest()

    if actual_hash != expected_hash:
        raise RuntimeError(
            f"Frozen file has changed: {filename}"
        )

selected_model = selection["selected_model"]

models = list(dict.fromkeys([
    selected_model,
    "M01_Naive",
    "M02_Seasonal_Naive"
]))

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

assert df["split"].tolist() == (
    ["train"] * 36
    + ["validation"] * 12
    + ["test"] * 12
)

results = []
failures = []
warning_records = []

print("\n=== FINAL TEST EVALUATION ===")
print("Selected model:", selected_model)
print("Period: January - December 2025")
print("Forecast horizon: 1 month")
print("Strategy: Expanding window")
print("Frozen file hashes: Verified")
print("Model reselection: Prohibited")

for model in models:

    print(f"\nEvaluating {model}...")

    successful = 0

    for idx in range(48, 60):

        history = df.iloc[:idx]
        row = df.iloc[idx]

        assert history["month"].max() < row["month"]

        actual = float(row[TARGET])
        previous = float(history[TARGET].iloc[-1])

        caught = []

        try:

            with warnings.catch_warnings(
                record=True
            ) as caught:

                warnings.simplefilter("always")

                forecast = forecast_model(
                    model,
                    history[TARGET].values
                )

            error = forecast - actual
            absolute_error = abs(error)

            asymmetric_loss = (
                2 * absolute_error
                if error > 0
                else absolute_error
            )

            results.append({
                "model": model,
                "forecast_origin":
                    history["month"].iloc[-1],
                "forecast_month": row["month"],
                "training_observations": len(history),
                "previous_actual": previous,
                "actual": actual,
                "forecast": forecast,
                "error": error,
                "absolute_error": absolute_error,
                "squared_error": error ** 2,
                "asymmetric_loss": asymmetric_loss,
                "actual_change_pct":
                    100 * (actual / previous - 1),
                "forecast_change_pct":
                    100 * (forecast / previous - 1)
            })

            successful += 1

        except Exception as exc:

            failures.append({
                "model": model,
                "forecast_month": row["month"],
                "error_type": type(exc).__name__,
                "message": str(exc)
            })

        finally:

            for warning in caught:

                warning_records.append({
                    "model": model,
                    "forecast_month": row["month"],
                    "warning_type":
                        warning.category.__name__,
                    "message": str(warning.message)
                })

    print(f"Successful forecasts: {successful}/12")

forecasts = pd.DataFrame(results)

failure_df = pd.DataFrame(
    failures,
    columns=[
        "model",
        "forecast_month",
        "error_type",
        "message"
    ]
)

warning_df = pd.DataFrame(
    warning_records,
    columns=[
        "model",
        "forecast_month",
        "warning_type",
        "message"
    ]
)

forecasts.to_csv(
    OUTPUT / "test_forecasts.csv",
    index=False
)

failure_df.to_csv(
    OUTPUT / "test_model_failures.csv",
    index=False
)

warning_df.to_csv(
    OUTPUT / "test_model_warnings.csv",
    index=False
)

if len(forecasts) != len(models) * 12:
    raise RuntimeError(
        "Incomplete test evaluation. "
        "Review test_model_failures.csv. "
        "Do not reselect the model."
    )

metrics = []

for model in models:

    group = forecasts[
        forecasts["model"] == model
    ]

    metrics.append({
        "model": model,
        "role": (
            "Selected"
            if model == selected_model
            else "Benchmark"
        ),
        "observations": len(group),
        "MAE": group["absolute_error"].mean(),
        "RMSE": np.sqrt(
            group["squared_error"].mean()
        ),
        "MAAL": group["asymmetric_loss"].mean(),
        "bias": group["error"].mean(),
        "overestimation_count":
            (group["error"] > 0).sum(),
        "underestimation_count":
            (group["error"] < 0).sum()
    })

metrics = pd.DataFrame(metrics)

naive = metrics.loc[
    metrics["model"] == "M01_Naive"
].iloc[0]

for metric in ["MAE", "RMSE", "MAAL"]:

    metrics[f"{metric}_improvement_pct"] = (
        100 * (1 - metrics[metric] / naive[metric])
        if naive[metric] > 0
        else np.nan
    )

metrics.to_csv(
    OUTPUT / "test_metrics.csv",
    index=False
)

sensitivity = []

for model in models:

    group = forecasts[
        forecasts["model"] == model
    ]

    for weight in [1, 2, 3]:

        loss = np.where(
            group["error"] > 0,
            weight * group["absolute_error"],
            group["absolute_error"]
        )

        sensitivity.append({
            "model": model,
            "overprediction_weight": weight,
            "underprediction_weight": 1,
            "mean_loss": float(np.mean(loss))
        })

sensitivity = pd.DataFrame(sensitivity)

sensitivity.to_csv(
    OUTPUT / "test_loss_sensitivity.csv",
    index=False
)

validation = pd.read_csv(
    OUTPUT / "validation_metrics_all_models.csv"
)

comparison = validation[
    validation["model"].isin(models)
][["model", "MAE", "RMSE", "MAAL"]].merge(
    metrics[["model", "MAE", "RMSE", "MAAL"]],
    on="model",
    suffixes=("_validation", "_test")
)

comparison.to_csv(
    OUTPUT / "validation_test_comparison.csv",
    index=False
)

selected = metrics.loc[
    metrics["model"] == selected_model
].iloc[0]

print("\n=== TEST FORECASTS ===")

print(
    forecasts[[
        "model",
        "forecast_month",
        "training_observations",
        "actual",
        "forecast",
        "error"
    ]].round(2).to_string(index=False)
)

print("\n=== TEST METRICS ===")

print(
    metrics.round(4).to_string(index=False)
)

print("\n=== VALIDATION VS TEST ===")

print(
    comparison.round(4).to_string(index=False)
)

print("\n=== LOSS SENSITIVITY ===")

print(
    sensitivity.round(4).to_string(index=False)
)

print("\n=== REALITY CHECK ===")

for metric in ["MAE", "RMSE", "MAAL"]:

    improvement = selected[
        f"{metric}_improvement_pct"
    ]

    print(
        f"{metric} improvement vs Naive: "
        f"{improvement:.4f}%"
    )

if selected["MAAL"] < naive["MAAL"]:

    print("Selected model outperformed Naive.")

elif selected["MAAL"] > naive["MAAL"]:

    print("Selected model underperformed Naive.")

else:

    print("Selected model tied with Naive.")

seasonal = metrics.loc[
    metrics["model"] == "M02_Seasonal_Naive"
].iloc[0]

print(
    "Outperformed Seasonal Naive by MAAL:",
    bool(selected["MAAL"] < seasonal["MAAL"])
)

print("Selected model remains:", selected_model)
print("Model reselection: NOT PERFORMED")
print("Successful forecasts:", len(forecasts))
print("Failures:", len(failure_df))
print("Warnings:", len(warning_df))

print("\nAll test results saved.")