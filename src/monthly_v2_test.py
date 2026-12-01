from pathlib import Path
import hashlib
import json
import warnings

import numpy as np
import pandas as pd

from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import confusion_matrix

from monthly_v2_models import (
    TARGET,
    BRENT,
    FX,
    forecast_model
)

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "outputs/monthly_v2"

with open(
    OUTPUT / "system_selection.json",
    encoding="utf-8"
) as file:
    selection = json.load(file)

assert selection["selection_status"] == "system_frozen"
assert not selection["test_reselection_allowed"]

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

MODEL = selection["selected_point_model"]
INTERVAL = selection["selected_interval_method"]
WARNING = selection["selected_warning_method"]

MODELS = list(dict.fromkeys([
    MODEL,
    "M01_Naive",
    "M02_Seasonal_Naive"
]))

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

assert df["split"].value_counts().to_dict() == {
    "train": 84,
    "validation": 36,
    "test": 10
}

values = df[[TARGET, BRENT, FX]].to_numpy()

assert np.isfinite(values).all()
assert (values > 0).all()

assert np.allclose(
    df[TARGET],
    df[BRENT] * df[FX]
)

calibration = pd.read_csv(
    OUTPUT / "interval_calibration_errors.csv",
    parse_dates=["month"]
)

assert len(calibration) == 84

assert calibration["month"].max() == pd.Timestamp(
    "2025-12-01"
)

calibration = calibration.to_dict("records")

df["target_return"] = np.log(df[TARGET]).diff()

df["actual_change_pct"] = (
    df[TARGET].pct_change() * 100
)

df["adverse_event"] = (
    df["actual_change_pct"] <= -5
).astype(int)

df["lagged_brent_return"] = (
    np.log(df[BRENT]).diff().shift(1)
)

df["lagged_fx_return"] = (
    np.log(df[FX]).diff().shift(1)
)

df["lagged_volatility"] = (
    df["target_return"]
    .rolling(6)
    .std(ddof=1)
    .shift(1)
)

FEATURES = [
    "lagged_brent_return",
    "lagged_fx_return",
    "lagged_volatility"
]

point_results = []
interval_results = []
warning_results = []
logistic_results = []
warning_log = []

print("=== V2 FINAL REALITY CHECK ===")
print("Frozen files verified:",
      len(selection["file_hashes_sha256"]))
print("Point model:", MODEL)
print("Interval method:", INTERVAL)
print("Warning policy:", WARNING)
print("Test observations: 10")

for idx in range(120, 130):

    history = df.iloc[:idx].copy()

    month = df.loc[idx, "month"]

    assert history["month"].max() < month

    previous = float(history[TARGET].iloc[-1])

    forecasts = {}

    print(
        f"Forecasting {month:%Y-%m}...",
        flush=True
    )

    for model in MODELS:

        with warnings.catch_warnings(
            record=True
        ) as caught:

            warnings.simplefilter("always")

            forecasts[model] = forecast_model(
                model,
                history
            )

        for item in caught:

            warning_log.append({
                "month": month,
                "model": model,
                "category": item.category.__name__,
                "message": str(item.message)
            })

    forecast = forecasts[MODEL]

    returns = np.diff(
        np.log(history[TARGET].to_numpy())
    )

    scale = previous * max(
        np.std(returns[-6:], ddof=1),
        0.01
    )

    past = pd.DataFrame(calibration)

    assert past["month"].max() < month

    bounds = {}

    for method in [
        "Empirical",
        "Volatility_Adjusted"
    ]:

        if method == "Empirical":

            low, high = np.quantile(
                past["error"],
                [0.10, 0.90]
            )

        else:

            low, high = np.quantile(
                past["standardized_error"],
                [0.10, 0.90]
            )

            low *= scale
            high *= scale

        lower = max(0.0, forecast + low)
        upper = max(0.0, forecast + high)

        assert lower <= upper

        bounds[method] = (lower, upper)

    selected_lower, selected_upper = bounds[
        INTERVAL
    ]

    forecast_change = (
        forecast / previous - 1
    ) * 100

    lower_change = (
        selected_lower / previous - 1
    ) * 100

    alerts = {
        "W01_Never_Alert": 0,
        "W02_Always_Alert": 1,
        "W03_Point_Forecast": int(
            forecast_change <= -5
        ),
        "W04_Lower_Bound": int(
            lower_change <= -5
        )
    }

    logistic_history = history.dropna(
        subset=FEATURES + [
            "actual_change_pct"
        ]
    )

    y_train = logistic_history[
        "adverse_event"
    ]

    assert y_train.sum() >= 10
    assert (len(y_train) - y_train.sum()) >= 10

    classifier = make_pipeline(
        StandardScaler(),
        LogisticRegression(
            penalty="l2",
            C=1.0,
            class_weight="balanced",
            solver="lbfgs",
            max_iter=2000,
            random_state=42
        )
    )

    with warnings.catch_warnings(
        record=True
    ) as caught:

        warnings.simplefilter("always")

        classifier.fit(
            logistic_history[FEATURES],
            y_train
        )

        score = float(
            classifier.predict_proba(
                df.loc[[idx], FEATURES]
            )[0, 1]
        )

    for item in caught:

        warning_log.append({
            "month": month,
            "model": "Logistic_Regression",
            "category": item.category.__name__,
            "message": str(item.message)
        })

    assert np.isfinite(score)
    assert 0 <= score <= 1

    for method, threshold in [
        ("W05_Logistic_030", 0.30),
        ("W06_Logistic_050", 0.50),
        ("W07_Logistic_070", 0.70)
    ]:

        alerts[method] = int(
            score >= threshold
        )

    # Reveal the outcome only after forecasts,
    # intervals and warning decisions are formed.

    actual = float(df.loc[idx, TARGET])

    actual_change = (
        actual / previous - 1
    ) * 100

    event = int(actual_change <= -5)

    logistic_results.append({
        "forecast_month": month,
        "training_observations": len(
            logistic_history
        ),
        "historical_adverse_events": int(
            y_train.sum()
        ),
        "logistic_score": score,
        "actual_event": event
    })

    for model, prediction in forecasts.items():

        error = prediction - actual

        point_results.append({
            "model": model,
            "role": (
                "Selected"
                if model == MODEL
                else "Benchmark"
            ),
            "forecast_month": month,
            "training_observations": len(history),
            "previous_actual": previous,
            "actual": actual,
            "forecast": prediction,
            "error": error,
            "absolute_error": abs(error),
            "squared_error": error ** 2,
            "asymmetric_loss": abs(error) * (
                2 if error > 0 else 1
            ),
            "actual_change_pct": actual_change,
            "forecast_change_pct": (
                prediction / previous - 1
            ) * 100
        })

    for method, (lower, upper) in bounds.items():

        covered = lower <= actual <= upper

        interval_score = (
            upper - lower
            + 10 * max(lower - actual, 0)
            + 10 * max(actual - upper, 0)
        )

        interval_results.append({
            "model": MODEL,
            "method": method,
            "forecast_month": month,
            "calibration_observations": len(past),
            "previous_actual": previous,
            "actual": actual,
            "forecast": forecast,
            "volatility_scale": scale,
            "lower_80": lower,
            "upper_80": upper,
            "interval_width": upper - lower,
            "covered": covered,
            "below_interval": actual < lower,
            "above_interval": actual > upper,
            "interval_score": interval_score,
            "lower_change_pct": (
                lower / previous - 1
            ) * 100
        })

    for method, alert in alerts.items():

        fp = int(alert == 1 and event == 0)
        fn = int(alert == 0 and event == 1)

        warning_results.append({
            "method": method,
            "forecast_month": month,
            "actual_change_pct": actual_change,
            "forecast_change_pct": forecast_change,
            "lower_change_pct": lower_change,
            "actual_event": event,
            "predicted_alert": alert,
            "logistic_score": (
                score
                if "Logistic" in method
                else np.nan
            ),
            "false_alarm": fp,
            "missed_event": fn,
            "warning_loss": 3 * fn + fp
        })

    error = actual - forecast

    calibration.append({
        "month": month,
        "split": "test",
        "actual": actual,
        "forecast": forecast,
        "error": error,
        "volatility_scale": scale,
        "standardized_error": error / scale
    })

points = pd.DataFrame(point_results)
intervals = pd.DataFrame(interval_results)
alerts = pd.DataFrame(warning_results)
logistic = pd.DataFrame(logistic_results)

assert len(points) == len(MODELS) * 10
assert len(intervals) == 20
assert len(alerts) == 70
assert len(calibration) == 94

point_metrics = []
loss_sensitivity = []

for model, group in points.groupby("model"):

    point_metrics.append({
        "model": model,
        "role": group["role"].iloc[0],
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

    for weight in [1, 2, 3]:

        loss = (
            group["absolute_error"]
            * np.where(
                group["error"] > 0,
                weight,
                1
            )
        )

        loss_sensitivity.append({
            "model": model,
            "overprediction_weight": weight,
            "mean_loss": loss.mean()
        })

point_metrics = pd.DataFrame(point_metrics)

baseline = point_metrics.loc[
    point_metrics["model"] == "M01_Naive"
].iloc[0]

for metric in ["MAE", "RMSE", "MAAL"]:

    point_metrics[
        f"{metric}_improvement_pct"
    ] = (
        1 - point_metrics[metric]
        / baseline[metric]
    ) * 100

interval_metrics = []

for method, group in intervals.groupby("method"):

    interval_metrics.append({
        "method": method,
        "role": (
            "Selected"
            if method == INTERVAL
            else "Benchmark"
        ),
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
        "mean_interval_width": (
            group["interval_width"].mean()
        ),
        "mean_interval_score": (
            group["interval_score"].mean()
        )
    })

interval_metrics = pd.DataFrame(
    interval_metrics
)

baseline_mis = interval_metrics.loc[
    interval_metrics["method"] == "Empirical",
    "mean_interval_score"
].iloc[0]

interval_metrics["MIS_improvement_pct"] = (
    1 - interval_metrics["mean_interval_score"]
    / baseline_mis
) * 100

warning_metrics = []
warning_sensitivity = []

for method, group in alerts.groupby("method"):

    tn, fp, fn, tp = confusion_matrix(
        group["actual_event"],
        group["predicted_alert"],
        labels=[0, 1]
    ).ravel()

    recall = (
        tp / (tp + fn)
        if tp + fn > 0
        else np.nan
    )

    specificity = (
        tn / (tn + fp)
        if tn + fp > 0
        else np.nan
    )

    precision = (
        tp / (tp + fp)
        if tp + fp > 0
        else np.nan
    )

    f1 = (
        2 * tp / (2 * tp + fp + fn)
        if 2 * tp + fp + fn > 0
        else np.nan
    )

    warning_metrics.append({
        "method": method,
        "role": (
            "Selected"
            if method == WARNING
            else "Comparison"
        ),
        "observations": len(group),
        "TP": int(tp),
        "TN": int(tn),
        "FP": int(fp),
        "FN": int(fn),
        "accuracy_pct": (
            (tp + tn) / len(group) * 100
        ),
        "recall_pct": recall * 100,
        "precision_pct": precision * 100,
        "specificity_pct": specificity * 100,
        "balanced_accuracy_pct": (
            (recall + specificity) / 2 * 100
        ),
        "F1": f1,
        "total_warning_loss": int(
            3 * fn + fp
        ),
        "mean_warning_loss": (
            (3 * fn + fp) / len(group)
        )
    })

    for cost in [1, 2, 3, 4, 5]:

        warning_sensitivity.append({
            "method": method,
            "missed_event_cost": cost,
            "false_alarm_cost": 1,
            "total_warning_loss": int(
                cost * fn + fp
            )
        })

warning_metrics = pd.DataFrame(
    warning_metrics
)

files = {
    "test_forecasts.csv": points,
    "test_metrics.csv": point_metrics,
    "test_loss_sensitivity.csv": pd.DataFrame(
        loss_sensitivity
    ),
    "test_prediction_intervals.csv": intervals,
    "test_interval_metrics.csv": interval_metrics,
    "test_warning_predictions.csv": alerts,
    "test_warning_metrics.csv": warning_metrics,
    "test_warning_sensitivity.csv": pd.DataFrame(
        warning_sensitivity
    ),
    "test_logistic_diagnostics.csv": logistic,
    "final_interval_calibration.csv": pd.DataFrame(
        calibration
    ),
    "test_model_warnings.csv": pd.DataFrame(
        warning_log,
        columns=[
            "month",
            "model",
            "category",
            "message"
        ]
    )
}

for filename, table in files.items():

    table.to_csv(
        OUTPUT / filename,
        index=False
    )

print("\n=== POINT FORECAST REALITY CHECK ===")

print(
    point_metrics.round(4).to_string(
        index=False
    )
)

print("\n=== PREDICTION INTERVAL REALITY CHECK ===")

print(
    interval_metrics.round(4).to_string(
        index=False
    )
)

print("\n=== EARLY WARNING REALITY CHECK ===")

print(
    warning_metrics[
        [
            "method",
            "role",
            "TP",
            "TN",
            "FP",
            "FN",
            "recall_pct",
            "precision_pct",
            "balanced_accuracy_pct",
            "total_warning_loss"
        ]
    ].round(4).to_string(index=False)
)

print("\n=== TEST SUMMARY ===")

print("Point forecasts:", len(points))
print("Prediction intervals:", len(intervals))
print("Warning classifications:", len(alerts))
print("Final calibration errors:", len(calibration))
print("Actual adverse events:", logistic["actual_event"].sum())
print("Warnings:", len(warning_log))

print("\nFrozen point model:", MODEL)
print("Frozen interval method:", INTERVAL)
print("Frozen warning policy:", WARNING)

print("Model reselection: NOT PERFORMED")
print("Final test evaluation: COMPLETED")
print("Results saved successfully.")