from pathlib import Path
import hashlib
import json

import numpy as np
import pandas as pd

from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import confusion_matrix

from monthly_v2_models import TARGET, BRENT, FX

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "outputs/monthly_v2"

EVENT_THRESHOLD = -5.0
MISSED_EVENT_COST = 3
FALSE_ALARM_COST = 1

THRESHOLDS = [0.30, 0.50, 0.70]

METHODS = [
    "W01_Never_Alert",
    "W02_Always_Alert",
    "W03_Point_Forecast",
    "W04_Lower_Bound",
    "W05_Logistic_030",
    "W06_Logistic_050",
    "W07_Logistic_070"
]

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

interval_ranking = pd.read_csv(
    OUTPUT / "validation_interval_metrics.csv"
)

INTERVAL_METHOD = (
    interval_ranking
    .sort_values("rank")
    .iloc[0]["method"]
)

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

intervals = pd.read_csv(
    OUTPUT / "validation_prediction_intervals.csv",
    parse_dates=["forecast_month"]
)

intervals = (
    intervals[
        (intervals["model"] == MODEL)
        & (
            intervals["method"]
            == INTERVAL_METHOD
        )
    ]
    .set_index("forecast_month")
    .sort_index()
)

assert len(intervals) == 36
assert intervals.index.is_unique

FEATURES = [
    "lagged_brent_return",
    "lagged_fx_return",
    "lagged_volatility"
]

df["target_return"] = np.log(
    df[TARGET]
).diff()

df["brent_return"] = np.log(
    df[BRENT]
).diff()

df["fx_return"] = np.log(
    df[FX]
).diff()

df["actual_change_pct"] = (
    df[TARGET].pct_change() * 100
)

df["adverse_event"] = (
    df["actual_change_pct"]
    <= EVENT_THRESHOLD
).astype(int)

df["lagged_brent_return"] = (
    df["brent_return"].shift(1)
)

df["lagged_fx_return"] = (
    df["fx_return"].shift(1)
)

df["lagged_volatility"] = (
    df["target_return"]
    .rolling(6)
    .std(ddof=1)
    .shift(1)
)

results = []
logistic_records = []

print("=== V2 EARLY WARNING SYSTEM ===")
print("Point model:", MODEL)
print("Interval method:", INTERVAL_METHOD)
print("Adverse event threshold:", EVENT_THRESHOLD)

for idx in range(84, 120):

    month = df.loc[idx, "month"]

    row = intervals.loc[month]

    history = (
        df.iloc[:idx]
        .dropna(
            subset=FEATURES + [
                "actual_change_pct"
            ]
        )
        .copy()
    )

    assert history["month"].max() < month

    X_train = history[FEATURES]

    y_train = history["adverse_event"]

    adverse_count = int(y_train.sum())

    non_adverse_count = int(
        len(y_train) - adverse_count
    )

    actual_event = int(
        df.loc[idx, "adverse_event"]
    )

    assert np.isclose(
        df.loc[idx, "actual_change_pct"],
        row["actual_change_pct"]
    )

    actual_change = float(
        row["actual_change_pct"]
    )

    forecast_change = float(
        row["forecast_change_pct"]
    )

    lower_change = float(
        row["lower_change_pct"]
    )

    alerts = {
        "W01_Never_Alert": 0,
        "W02_Always_Alert": 1,
        "W03_Point_Forecast": int(
            forecast_change <= EVENT_THRESHOLD
        ),
        "W04_Lower_Bound": int(
            lower_change <= EVENT_THRESHOLD
        )
    }

    score = np.nan

    logistic_status = "INELIGIBLE"

    if (
        adverse_count >= 10
        and non_adverse_count >= 10
    ):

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

        classifier.fit(
            X_train,
            y_train
        )

        X_future = df.loc[
            [idx],
            FEATURES
        ]

        score = float(
            classifier.predict_proba(
                X_future
            )[0, 1]
        )

        assert 0 <= score <= 1

        logistic_status = "SUCCESS"

        for method, threshold in zip(
            METHODS[4:],
            THRESHOLDS
        ):

            alerts[method] = int(
                score >= threshold
            )

    logistic_records.append({
        "forecast_month": month,
        "training_observations": len(history),
        "historical_adverse_events": adverse_count,
        "historical_non_adverse_events": (
            non_adverse_count
        ),
        "logistic_status": logistic_status,
        "logistic_score": score,
        "actual_event": actual_event
    })

    for method, alert in alerts.items():

        false_alarm = int(
            alert == 1
            and actual_event == 0
        )

        missed_event = int(
            alert == 0
            and actual_event == 1
        )

        warning_loss = (
            MISSED_EVENT_COST * missed_event
            + FALSE_ALARM_COST * false_alarm
        )

        results.append({
            "method": method,
            "forecast_month": month,
            "actual_change_pct": actual_change,
            "forecast_change_pct": forecast_change,
            "lower_change_pct": lower_change,
            "actual_event": actual_event,
            "predicted_alert": alert,
            "logistic_score": (
                score
                if method.startswith(
                    ("W05", "W06", "W07")
                )
                else np.nan
            ),
            "false_alarm": false_alarm,
            "missed_event": missed_event,
            "warning_loss": warning_loss
        })

results = pd.DataFrame(results)

logistic_records = pd.DataFrame(
    logistic_records
)

assert not results.duplicated(
    ["method", "forecast_month"]
).any()

metrics = []

for method in METHODS:

    group = results[
        results["method"] == method
    ]

    n = len(group)

    eligible = n == 36

    if n == 0:

        metrics.append({
            "method": method,
            "observations": 0,
            "eligible": False
        })

        continue

    actual = group["actual_event"]

    predicted = group["predicted_alert"]

    tn, fp, fn, tp = confusion_matrix(
        actual,
        predicted,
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

    balanced_accuracy = (
        recall + specificity
    ) / 2

    metrics.append({
        "method": method,
        "observations": n,
        "eligible": eligible,
        "actual_adverse_events": int(tp + fn),
        "predicted_alerts": int(tp + fp),
        "TP": int(tp),
        "TN": int(tn),
        "FP": int(fp),
        "FN": int(fn),
        "accuracy_pct": (
            (tp + tn) / n * 100
        ),
        "balanced_accuracy_pct": (
            balanced_accuracy * 100
        ),
        "recall_pct": recall * 100,
        "precision_pct": precision * 100,
        "specificity_pct": specificity * 100,
        "F1": f1,
        "total_warning_loss": int(
            group["warning_loss"].sum()
        ),
        "mean_warning_loss": group[
            "warning_loss"
        ].mean()
    })

metrics = pd.DataFrame(metrics)

simplicity_order = [
    "W01_Never_Alert",
    "W02_Always_Alert",
    "W03_Point_Forecast",
    "W04_Lower_Bound",
    "W07_Logistic_070",
    "W06_Logistic_050",
    "W05_Logistic_030"
]

metrics["simplicity_rank"] = metrics[
    "method"
].map({
    method: rank
    for rank, method in enumerate(
        simplicity_order
    )
})

ranking = (
    metrics[metrics["eligible"]]
    .sort_values(
        [
            "mean_warning_loss",
            "balanced_accuracy_pct",
            "FP",
            "simplicity_rank"
        ],
        ascending=[
            True,
            False,
            True,
            True
        ]
    )
    .reset_index(drop=True)
)

ranking.insert(
    0,
    "rank",
    np.arange(1, len(ranking) + 1)
)

results.to_csv(
    OUTPUT / "validation_warning_predictions.csv",
    index=False
)

metrics.to_csv(
    OUTPUT / "validation_warning_metrics.csv",
    index=False
)

ranking.to_csv(
    OUTPUT / "validation_warning_ranking.csv",
    index=False
)

logistic_records.to_csv(
    OUTPUT / "validation_logistic_diagnostics.csv",
    index=False
)

print("\n=== LOGISTIC ELIGIBILITY ===")

print(
    logistic_records[
        "logistic_status"
    ].value_counts().to_string()
)

print(
    "Minimum historical adverse events:",
    logistic_records[
        "historical_adverse_events"
    ].min()
)

print(
    "Minimum historical non-adverse events:",
    logistic_records[
        "historical_non_adverse_events"
    ].min()
)

print("\n=== VALIDATION EVENTS ===")

print(
    "Actual adverse events:",
    logistic_records["actual_event"].sum()
)

print(
    "Non-adverse months:",
    36 - logistic_records[
        "actual_event"
    ].sum()
)

print("\n=== WARNING METHOD RANKING ===")

print(
    ranking[
        [
            "rank",
            "method",
            "observations",
            "TP",
            "TN",
            "FP",
            "FN",
            "recall_pct",
            "precision_pct",
            "balanced_accuracy_pct",
            "F1",
            "total_warning_loss",
            "mean_warning_loss"
        ]
    ].round(4).to_string(index=False)
)

print(
    "\nBest warning method:",
    ranking.iloc[0]["method"]
)

print(
    "Final test evaluation: NOT PERFORMED"
)

print("\nResults saved successfully.")