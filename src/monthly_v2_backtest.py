from pathlib import Path
import pandas as pd
import numpy as np
import warnings

from monthly_v2_models import (
    MODEL_NAMES,
    TARGET,
    forecast_model
)

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "outputs/monthly_v2"

OUTPUT.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(
    ROOT / "data/processed/monthly_v2_oil_risk_dataset.csv",
    parse_dates=["month"]
)

df = (
    df[df["month"] < "2026-01-01"]
    .sort_values("month")
    .reset_index(drop=True)
)

assert len(df) == 120

assert df["month"].tolist() == list(
    pd.date_range(
        "2016-01-01",
        "2025-12-01",
        freq="MS"
    )
)

assert df["split"].value_counts().to_dict() == {
    "train": 84,
    "validation": 36
}

predictions = []
failures = []
warning_records = []

for model in MODEL_NAMES:

    print(f"Running {model}...", flush=True)

    for idx in range(84, 120):

        history = df.iloc[:idx].copy()

        month = df.loc[idx, "month"]

        assert history["month"].max() < month

        with warnings.catch_warnings(record=True) as caught:

            warnings.simplefilter("always")

            try:

                forecast = forecast_model(
                    model,
                    history
                )

                actual = float(
                    df.loc[idx, TARGET]
                )

                previous = float(
                    history[TARGET].iloc[-1]
                )

                error = forecast - actual

                absolute_error = abs(error)

                asymmetric_loss = (
                    2 * absolute_error
                    if error > 0
                    else absolute_error
                )

                predictions.append({
                    "model": model,
                    "forecast_month": month,
                    "training_observations": len(history),
                    "actual": actual,
                    "forecast": forecast,
                    "previous_actual": previous,
                    "error": error,
                    "absolute_error": absolute_error,
                    "squared_error": error ** 2,
                    "asymmetric_loss": asymmetric_loss,
                    "actual_change_pct": (
                        actual / previous - 1
                    ) * 100,
                    "forecast_change_pct": (
                        forecast / previous - 1
                    ) * 100
                })

            except Exception as exc:

                failures.append({
                    "model": model,
                    "forecast_month": month,
                    "error_type": type(exc).__name__,
                    "error": str(exc)
                })

        for warning in caught:

            warning_records.append({
                "model": model,
                "forecast_month": month,
                "category": warning.category.__name__,
                "message": str(warning.message)
            })

predictions = pd.DataFrame(predictions)

failures = pd.DataFrame(
    failures,
    columns=[
        "model",
        "forecast_month",
        "error_type",
        "error"
    ]
)

warning_records = pd.DataFrame(
    warning_records,
    columns=[
        "model",
        "forecast_month",
        "category",
        "message"
    ]
)

assert len(predictions) + len(failures) == 576

assert not predictions.duplicated(
    ["model", "forecast_month"]
).any()

metrics = []

for model in MODEL_NAMES:

    group = predictions[
        predictions["model"] == model
    ]

    observations = len(group)

    eligible = observations == 36

    metrics.append({
        "model": model,
        "observations": observations,
        "eligible": eligible,
        "MAE": group["absolute_error"].mean(),
        "RMSE": np.sqrt(
            group["squared_error"].mean()
        ),
        "MAAL": group["asymmetric_loss"].mean(),
        "bias": group["error"].mean(),
        "overpredictions": (
            group["error"] > 0
        ).sum(),
        "underpredictions": (
            group["error"] < 0
        ).sum()
    })

metrics = pd.DataFrame(metrics)

baseline = metrics[
    metrics["model"] == "M01_Naive"
].iloc[0]

assert baseline["eligible"]

for metric in ["MAE", "RMSE", "MAAL"]:

    metrics[f"{metric}_improvement_pct"] = (
        1 - metrics[metric] / baseline[metric]
    ) * 100

simplicity_order = [
    "M01_Naive",
    "M02_Seasonal_Naive",
    "M03_SES",
    "M09_Log_Random_Walk_Drift",
    "M06_ARIMA_010_Drift",
    "M05_AR1",
    "M10_Log_Difference_AR1",
    "M04_Holt",
    "M12_Damped_Holt",
    "M11_Log_Difference_AR2",
    "M07_ARIMA_110",
    "M08_ARIMA_011",
    "M13_Dynamic_OLS",
    "M16_Component_Mixed",
    "M15_Component_AR",
    "M14_ARIMAX"
]

metrics["simplicity_rank"] = metrics[
    "model"
].map({
    model: rank
    for rank, model in enumerate(simplicity_order)
})

ranking = (
    metrics[metrics["eligible"]]
    .sort_values(
        [
            "MAAL",
            "MAE",
            "RMSE",
            "simplicity_rank"
        ]
    )
    .reset_index(drop=True)
)

ranking.insert(
    0,
    "rank",
    np.arange(1, len(ranking) + 1)
)

predictions.to_csv(
    OUTPUT / "validation_forecasts_all_models.csv",
    index=False
)

metrics.to_csv(
    OUTPUT / "validation_metrics_all_models.csv",
    index=False
)

ranking.to_csv(
    OUTPUT / "validation_model_ranking.csv",
    index=False
)

failures.to_csv(
    OUTPUT / "validation_model_failures.csv",
    index=False
)

warning_records.to_csv(
    OUTPUT / "validation_model_warnings.csv",
    index=False
)

print("\n=== V2 VALIDATION SUMMARY ===")
print("Expected forecasts:", 576)
print("Successful forecasts:", len(predictions))
print("Failed forecasts:", len(failures))
print("Warnings:", len(warning_records))
print("Eligible models:", len(ranking))

print("\n=== MODEL RANKING ===")

print(
    ranking[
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

if not failures.empty:

    print("\n=== FAILURES ===")
    print(failures.to_string(index=False))

if not warning_records.empty:

    print("\n=== WARNING SUMMARY ===")

    print(
        warning_records.groupby(
            ["model", "category"]
        ).size().to_string()
    )

print("\nResults saved successfully.")