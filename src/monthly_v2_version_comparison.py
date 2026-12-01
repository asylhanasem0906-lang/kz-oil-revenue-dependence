from pathlib import Path
import hashlib
import json

import numpy as np
import pandas as pd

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

    actual = hashlib.sha256(
        (ROOT / name).read_bytes()
    ).hexdigest()

    if actual != expected:
        raise RuntimeError(
            f"Frozen file changed: {name}"
        )

assert selection["selected_point_model"] == "M05_AR1"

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

results = []

for idx in range(120, 130):

    month = df.loc[idx, "month"]

    full_history = df.iloc[:idx].copy()

    short_history = full_history[
        full_history["month"]
        >= pd.Timestamp("2021-01-01")
    ].copy()

    assert len(full_history) == idx
    assert len(short_history) == idx - 60

    assert full_history["month"].max() < month
    assert short_history["month"].max() < month

    previous = float(
        full_history[TARGET].iloc[-1]
    )

    forecasts = {
        "V1_Style_AR1": (
            forecast_model(
                "M05_AR1",
                short_history
            ),
            len(short_history)
        ),

        "V2_AR1": (
            forecast_model(
                "M05_AR1",
                full_history
            ),
            len(full_history)
        ),

        "Naive": (
            previous,
            1
        )
    }

    actual = float(df.loc[idx, TARGET])

    for version, (prediction, n) in forecasts.items():

        error = prediction - actual

        results.append({
            "version": version,
            "forecast_month": month,
            "training_observations": n,
            "actual": actual,
            "forecast": prediction,
            "error": error,
            "absolute_error": abs(error),
            "squared_error": error ** 2,
            "asymmetric_loss": abs(error) * (
                2 if error > 0 else 1
            )
        })

results = pd.DataFrame(results)

assert len(results) == 30

metrics = []

for version, group in results.groupby("version"):

    metrics.append({
        "version": version,
        "observations": len(group),
        "MAE": group["absolute_error"].mean(),
        "RMSE": np.sqrt(
            group["squared_error"].mean()
        ),
        "MAAL": group["asymmetric_loss"].mean(),
        "bias": group["error"].mean(),
        "overpredictions": int(
            (group["error"] > 0).sum()
        ),
        "underpredictions": int(
            (group["error"] < 0).sum()
        )
    })

metrics = pd.DataFrame(metrics)

naive = metrics.loc[
    metrics["version"] == "Naive"
].iloc[0]

v1 = metrics.loc[
    metrics["version"] == "V1_Style_AR1"
].iloc[0]

v2 = metrics.loc[
    metrics["version"] == "V2_AR1"
].iloc[0]

for metric in ["MAE", "RMSE", "MAAL"]:

    metrics[
        f"{metric}_improvement_vs_naive_pct"
    ] = (
        1 - metrics[metric] / naive[metric]
    ) * 100

improvement = pd.DataFrame([
    {
        "metric": metric,
        "V1_style_AR1": v1[metric],
        "V2_AR1": v2[metric],
        "V2_improvement_pct": (
            1 - v2[metric] / v1[metric]
        ) * 100
    }
    for metric in ["MAE", "RMSE", "MAAL"]
])

frozen_test = pd.read_csv(
    OUTPUT / "test_forecasts.csv",
    parse_dates=["forecast_month"]
)

frozen_test = frozen_test[
    frozen_test["model"] == "M05_AR1"
]

comparison = results[
    results["version"] == "V2_AR1"
].merge(
    frozen_test[
        ["forecast_month", "forecast", "actual"]
    ],
    on="forecast_month",
    suffixes=("_comparison", "_frozen"),
    validate="one_to_one"
)

assert len(comparison) == 10

assert np.allclose(
    comparison["forecast_comparison"],
    comparison["forecast_frozen"],
    rtol=1e-10,
    atol=1e-6
)

assert np.allclose(
    comparison["actual_comparison"],
    comparison["actual_frozen"]
)

results.to_csv(
    OUTPUT / "v1_v2_common_period_forecasts.csv",
    index=False
)

metrics.to_csv(
    OUTPUT / "v1_v2_common_period_metrics.csv",
    index=False
)

improvement.to_csv(
    OUTPUT / "v1_v2_history_expansion_effect.csv",
    index=False
)

print("=== V1 / V2 COMMON-PERIOD COMPARISON ===")

print("Test period: January-October 2026")
print("Identical target and data methodology")
print("Identical forecasting specification")
print("Only historical window length differs")

print("\n=== FORECAST PERFORMANCE ===")

print(
    metrics.round(4).to_string(index=False)
)

print("\n=== EFFECT OF HISTORY EXPANSION ===")

print(
    improvement.round(4).to_string(index=False)
)

print("\nFrozen V2 forecasts reproduced: 10/10")
print("Comparison type: exploratory")
print("Model reselection: NOT PERFORMED")
print("Results saved successfully.")