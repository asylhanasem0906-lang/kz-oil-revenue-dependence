from pathlib import Path
import warnings
import pandas as pd
import numpy as np

from monthly_models import (
    MODEL_NAMES,
    forecast_model
)

ROOT = Path(__file__).resolve().parents[1]

DATA = ROOT / "data/processed/monthly_oil_risk_dataset.csv"

OUTPUT = ROOT / "outputs/monthly"
OUTPUT.mkdir(parents=True, exist_ok=True)

TARGET = "oil_price_kzt_per_barrel"

df = pd.read_csv(DATA)
df["month"] = pd.to_datetime(df["month"])

df = (
    df[df["split"].isin(["train", "validation"])]
    .sort_values("month")
    .reset_index(drop=True)
)

assert len(df) == 48
assert df["month"].is_unique
assert df[TARGET].notna().all()
assert np.isfinite(df[TARGET]).all()
assert (df[TARGET] > 0).all()

assert df["month"].tolist() == pd.date_range(
    "2021-01-01",
    "2024-12-01",
    freq="MS"
).tolist()

assert df["split"].tolist() == (
    ["train"] * 36 + ["validation"] * 12
)

results = []
failures = []
warning_records = []

print("\n=== ROLLING-ORIGIN BACKTEST ===")
print("Models:", len(MODEL_NAMES))
print("Validation observations: 12")
print("Planned forecasts: 108")
print("Test sample: Excluded")

for model in MODEL_NAMES:

    print(f"\nEvaluating {model}...")

    successful = 0

    for idx in range(36, 48):

        history = df.iloc[:idx]
        row = df.iloc[idx]

        assert history["month"].max() < row["month"]

        actual = float(row[TARGET])
        previous = float(history[TARGET].iloc[-1])

        caught = []

        try:

            with warnings.catch_warnings(record=True) as caught:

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

            successful += 1

        except Exception as exc:

            failures.append({
                "model": model,
                "forecast_month": row["month"],
                "training_observations": len(history),
                "error_type": type(exc).__name__,
                "message": str(exc)
            })

        finally:

            for warning in caught:

                warning_records.append({
                    "model": model,
                    "forecast_month": row["month"],
                    "warning_type": warning.category.__name__,
                    "message": str(warning.message)
                })

    print(f"Successful forecasts: {successful}/12")

forecasts = pd.DataFrame(results)

failure_df = pd.DataFrame(
    failures,
    columns=[
        "model",
        "forecast_month",
        "training_observations",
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

metrics = []

for model in MODEL_NAMES:

    group = forecasts[
        forecasts["model"] == model
    ]

    n = len(group)

    metrics.append({
        "model": model,
        "observations": n,
        "failed_forecasts": 12 - n,
        "eligible": n == 12,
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

naive = metrics.loc[
    metrics["model"] == "M01_Naive"
].iloc[0]

assert naive["eligible"]

for metric in ["MAE", "RMSE", "MAAL"]:

    metrics[f"{metric}_improvement_pct"] = np.where(
        metrics["eligible"] & (naive[metric] > 0),
        100 * (1 - metrics[metric] / naive[metric]),
        np.nan
    )

eligible = metrics[
    metrics["eligible"]
].copy()

eligible = eligible.sort_values(
    ["MAAL", "MAE", "RMSE"]
).reset_index(drop=True)

eligible.insert(
    0,
    "rank",
    range(1, len(eligible) + 1)
)

forecasts.to_csv(
    OUTPUT / "validation_forecasts_all_models.csv",
    index=False
)

metrics.to_csv(
    OUTPUT / "validation_metrics_all_models.csv",
    index=False
)

eligible.to_csv(
    OUTPUT / "validation_model_ranking.csv",
    index=False
)

failure_df.to_csv(
    OUTPUT / "validation_model_failures.csv",
    index=False
)

warning_df.to_csv(
    OUTPUT / "validation_model_warnings.csv",
    index=False
)

print("\n=== BACKTEST SUMMARY ===")
print("Planned forecasts:", 108)
print("Successful forecasts:", len(forecasts))
print("Failed forecasts:", len(failure_df))
print("Warnings recorded:", len(warning_df))
print("Eligible models:", len(eligible))

print("\n=== VALIDATION MODEL RANKING ===")

print(
    eligible[
        [
            "rank",
            "model",
            "observations",
            "MAE",
            "RMSE",
            "MAAL",
            "bias",
            "MAAL_improvement_pct"
        ]
    ].round(4).to_string(index=False)
)

print("\n=== INELIGIBLE MODELS ===")

ineligible = metrics[~metrics["eligible"]]

if ineligible.empty:

    print("None")

else:

    print(
        ineligible[
            [
                "model",
                "observations",
                "failed_forecasts"
            ]
        ].to_string(index=False)
    )

print("\n=== MODEL FAILURES ===")

if failure_df.empty:

    print("None")

else:

    print(failure_df.to_string(index=False))

print("\n=== WARNING SUMMARY ===")

if warning_df.empty:

    print("None")

else:

    print(
        warning_df.groupby(
            ["model", "warning_type"]
        ).size().to_string()
    )

print("\n=== TOP VALIDATION CANDIDATE ===")
print(eligible.iloc[0]["model"])

print("\nAll backtesting results saved.")