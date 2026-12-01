from pathlib import Path
import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parents[1]

DATA = ROOT / "data/processed/monthly_oil_risk_dataset.csv"

OUTPUT = ROOT / "outputs/monthly"
OUTPUT.mkdir(parents=True, exist_ok=True)

TARGET = "oil_price_kzt_per_barrel"

df = pd.read_csv(DATA)
df["month"] = pd.to_datetime(df["month"])

df = df.sort_values("month").reset_index(drop=True)

df = df[df["split"].isin(["train", "validation"])].copy()

assert len(df) == 48
assert df["month"].is_unique
assert df[TARGET].notna().all()
assert np.isfinite(df[TARGET]).all()
assert (df[TARGET] > 0).all()

expected_months = pd.date_range(
    "2021-01-01",
    "2024-12-01",
    freq="MS"
)

assert df["month"].tolist() == expected_months.tolist()

assert df["split"].tolist() == (
    ["train"] * 36 + ["validation"] * 12
)

results = []

validation = df[df["split"] == "validation"]

for idx, row in validation.iterrows():

    history = df.iloc[:idx]

    assert len(history) >= 36
    assert history["month"].max() < row["month"]

    actual = float(row[TARGET])
    previous = float(history[TARGET].iloc[-1])

    forecasts = {
        "M01_Naive": previous,
        "M02_Seasonal_Naive": float(
            history[TARGET].iloc[-12]
        )
    }

    for model, forecast in forecasts.items():

        error = forecast - actual
        absolute_error = abs(error)

        asymmetric_loss = (
            2 * absolute_error
            if error > 0
            else absolute_error
        )

        results.append({
            "model": model,
            "forecast_origin": history["month"].iloc[-1],
            "forecast_month": row["month"],
            "training_observations": len(history),
            "actual": actual,
            "forecast": forecast,
            "error": error,
            "absolute_error": absolute_error,
            "squared_error": error ** 2,
            "asymmetric_loss": asymmetric_loss,
            "actual_change_pct": (
                (actual / previous - 1) * 100
            ),
            "forecast_change_pct": (
                (forecast / previous - 1) * 100
            )
        })

forecasts = pd.DataFrame(results)

metrics = []

for model, group in forecasts.groupby("model"):

    metrics.append({
        "model": model,
        "observations": len(group),
        "MAE": group["absolute_error"].mean(),
        "RMSE": np.sqrt(
            group["squared_error"].mean()
        ),
        "MAAL": group["asymmetric_loss"].mean(),
        "bias": group["error"].mean(),
        "overestimation_count": (
            group["error"] > 0
        ).sum(),
        "underestimation_count": (
            group["error"] < 0
        ).sum()
    })

metrics = pd.DataFrame(metrics)

metrics = metrics.sort_values(
    ["MAAL", "MAE", "RMSE"]
).reset_index(drop=True)

naive = metrics.loc[
    metrics["model"] == "M01_Naive"
].iloc[0]

for metric in ["MAE", "RMSE", "MAAL"]:

    metrics[f"{metric}_improvement_pct"] = (
        100 * (1 - metrics[metric] / naive[metric])
        if naive[metric] > 0
        else np.nan
    )

assert len(forecasts) == 24
assert (metrics["observations"] == 12).all()

forecasts.to_csv(
    OUTPUT / "baseline_validation_forecasts.csv",
    index=False
)

metrics.to_csv(
    OUTPUT / "baseline_validation_metrics.csv",
    index=False
)

print("\n=== BASELINE FORECASTING ===")
print("Evaluation: Validation")
print("Period: January 2024 - December 2024")
print("Horizon: 1 month")
print("Strategy: Expanding window")
print("Test sample: Excluded")

print("\n=== MONTHLY FORECASTS ===")

print(
    forecasts[
        [
            "model",
            "forecast_month",
            "training_observations",
            "actual",
            "forecast",
            "error"
        ]
    ].round(2).to_string(index=False)
)

print("\n=== VALIDATION METRICS ===")
print(metrics.round(4).to_string(index=False))

print("\n=== BEST BASELINE BY MAAL ===")
print(metrics.iloc[0]["model"])

print("\nAll baseline results saved.")