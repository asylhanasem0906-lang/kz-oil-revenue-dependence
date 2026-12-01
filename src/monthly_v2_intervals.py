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

ALPHA = 0.20
METHODS = ["Empirical", "Volatility_Adjusted"]

with open(
    OUTPUT / "point_model_selection.json",
    encoding="utf-8"
) as file:

    selection = json.load(file)

for name, expected_hash in selection[
    "file_hashes_sha256"
].items():

    actual_hash = hashlib.sha256(
        (ROOT / name).read_bytes()
    ).hexdigest()

    if actual_hash != expected_hash:
        raise RuntimeError(
            f"Frozen file changed: {name}"
        )

MODEL = selection["selected_model"]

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

validation = pd.read_csv(
    OUTPUT / "validation_forecasts_all_models.csv",
    parse_dates=["forecast_month"]
)

validation = (
    validation[validation["model"] == MODEL]
    .set_index("forecast_month")
    .sort_index()
)

assert len(validation) == 36
assert validation.index.is_unique


def volatility_scale(history):

    values = history[TARGET].to_numpy(
        dtype=float
    )

    returns = np.diff(np.log(values))

    volatility = np.std(
        returns[-6:],
        ddof=1
    )

    scale = values[-1] * max(
        volatility,
        0.01
    )

    return float(scale)


def interval_score(actual, lower, upper):

    score = upper - lower

    if actual < lower:
        score += (
            2 / ALPHA
        ) * (lower - actual)

    elif actual > upper:
        score += (
            2 / ALPHA
        ) * (actual - upper)

    return float(score)


calibration = []
results = []

print("=== V2 INTERVAL CALIBRATION ===")
print("Selected model:", MODEL)

for idx in range(36, 84):

    history = df.iloc[:idx].copy()

    month = df.loc[idx, "month"]

    forecast = forecast_model(
        MODEL,
        history
    )

    actual = float(
        df.loc[idx, TARGET]
    )

    scale = volatility_scale(history)

    error = actual - forecast

    calibration.append({
        "month": month,
        "split": "train_calibration",
        "actual": actual,
        "forecast": forecast,
        "error": error,
        "volatility_scale": scale,
        "standardized_error": error / scale
    })

assert len(calibration) == 48

print(
    "Initial calibration observations:",
    len(calibration)
)

print("\n=== VALIDATION INTERVALS ===")

for idx in range(84, 120):

    history = df.iloc[:idx].copy()

    month = df.loc[idx, "month"]

    row = validation.loc[month]

    actual = float(
        df.loc[idx, TARGET]
    )

    forecast = float(
        row["forecast"]
    )

    previous = float(
        history[TARGET].iloc[-1]
    )

    assert np.isclose(
        actual,
        row["actual"]
    )

    assert np.isclose(
        previous,
        row["previous_actual"]
    )

    scale = volatility_scale(history)

    past = pd.DataFrame(calibration)

    assert past["month"].max() < month

    errors = past["error"].to_numpy()

    standardized_errors = past[
        "standardized_error"
    ].to_numpy()

    for method in METHODS:

        if method == "Empirical":

            q_low, q_high = np.quantile(
                errors,
                [0.10, 0.90]
            )

        else:

            q_low, q_high = np.quantile(
                standardized_errors,
                [0.10, 0.90]
            )

            q_low *= scale
            q_high *= scale

        lower = max(
            0.0,
            forecast + q_low
        )

        upper = max(
            0.0,
            forecast + q_high
        )

        assert lower <= upper

        covered = lower <= actual <= upper

        results.append({
            "model": MODEL,
            "method": method,
            "forecast_month": month,
            "calibration_observations": len(past),
            "actual": actual,
            "forecast": forecast,
            "previous_actual": previous,
            "volatility_scale": scale,
            "lower_80": lower,
            "upper_80": upper,
            "interval_width": upper - lower,
            "covered": covered,
            "below_interval": actual < lower,
            "above_interval": actual > upper,
            "interval_score": interval_score(
                actual,
                lower,
                upper
            ),
            "actual_change_pct": (
                actual / previous - 1
            ) * 100,
            "forecast_change_pct": (
                forecast / previous - 1
            ) * 100,
            "lower_change_pct": (
                lower / previous - 1
            ) * 100
        })

    error = actual - forecast

    calibration.append({
        "month": month,
        "split": "validation",
        "actual": actual,
        "forecast": forecast,
        "error": error,
        "volatility_scale": scale,
        "standardized_error": error / scale
    })

results = pd.DataFrame(results)
calibration = pd.DataFrame(calibration)

assert len(results) == 72
assert len(calibration) == 84

assert not results.duplicated(
    ["method", "forecast_month"]
).any()

metrics = []

for method in METHODS:

    group = results[
        results["method"] == method
    ]

    assert len(group) == 36

    metrics.append({
        "method": method,
        "observations": len(group),
        "nominal_coverage_pct": 80.0,
        "empirical_coverage_pct": (
            group["covered"].mean() * 100
        ),
        "covered_observations": int(
            group["covered"].sum()
        ),
        "below_interval": int(
            group["below_interval"].sum()
        ),
        "above_interval": int(
            group["above_interval"].sum()
        ),
        "mean_interval_width": group[
            "interval_width"
        ].mean(),
        "mean_interval_score": group[
            "interval_score"
        ].mean()
    })

metrics = pd.DataFrame(metrics)

baseline_score = metrics.loc[
    metrics["method"] == "Empirical",
    "mean_interval_score"
].iloc[0]

metrics["MIS_improvement_pct"] = (
    1 - metrics["mean_interval_score"]
    / baseline_score
) * 100

metrics["simplicity_rank"] = metrics[
    "method"
].map({
    "Empirical": 0,
    "Volatility_Adjusted": 1
})

ranking = metrics.sort_values(
    [
        "mean_interval_score",
        "simplicity_rank"
    ]
).reset_index(drop=True)

ranking.insert(
    0,
    "rank",
    np.arange(1, len(ranking) + 1)
)

results.to_csv(
    OUTPUT / "validation_prediction_intervals.csv",
    index=False
)

calibration.to_csv(
    OUTPUT / "interval_calibration_errors.csv",
    index=False
)

ranking.to_csv(
    OUTPUT / "validation_interval_metrics.csv",
    index=False
)

print("\n=== INTERVAL METHOD RANKING ===")

print(
    ranking.round(4).to_string(
        index=False
    )
)

print(
    "\nBest interval method:",
    ranking.iloc[0]["method"]
)

print(
    "Total validation intervals:",
    len(results)
)

print(
    "Final calibration observations:",
    len(calibration)
)

print(
    "Final test evaluation: NOT PERFORMED"
)

print("\nResults saved successfully.")