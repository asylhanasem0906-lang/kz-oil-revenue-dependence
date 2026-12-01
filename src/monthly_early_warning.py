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

test = pd.read_csv(
    OUTPUT / "test_forecasts.csv"
)

test["forecast_month"] = pd.to_datetime(
    test["forecast_month"]
)

models = [
    selected_model,
    "M01_Naive",
    "M02_Seasonal_Naive"
]

LEVELS = ["LOW", "MODERATE", "HIGH"]

SEVERITY = {
    "LOW": 0,
    "MODERATE": 1,
    "HIGH": 2
}

THRESHOLDS = {
    "sensitive": (-3, -8),
    "primary": (-5, -10),
    "conservative": (-7, -12)
}


def classify(change, moderate, high):

    if change <= high:
        return "HIGH"

    if change <= moderate:
        return "MODERATE"

    return "LOW"


def safe_divide(a, b):

    return a / b if b else np.nan


records = []
metrics = []
confusion_records = []

for scenario, thresholds in THRESHOLDS.items():

    moderate, high = thresholds

    for model in models:

        group = test[
            test["model"] == model
        ].sort_values(
            "forecast_month"
        ).copy()

        assert len(group) == 12

        group["actual_risk"] = (
            group["actual_change_pct"].apply(
                lambda x: classify(
                    x, moderate, high
                )
            )
        )

        group["predicted_risk"] = (
            group["forecast_change_pct"].apply(
                lambda x: classify(
                    x, moderate, high
                )
            )
        )

        group["threshold_scenario"] = scenario

        group["correct_classification"] = (
            group["actual_risk"]
            == group["predicted_risk"]
        )

        actual_adverse = (
            group["actual_risk"] != "LOW"
        )

        predicted_adverse = (
            group["predicted_risk"] != "LOW"
        )

        tp = int(
            (actual_adverse & predicted_adverse).sum()
        )

        tn = int(
            (~actual_adverse & ~predicted_adverse).sum()
        )

        fp = int(
            (~actual_adverse & predicted_adverse).sum()
        )

        fn = int(
            (actual_adverse & ~predicted_adverse).sum()
        )

        group["missed_adverse_event"] = (
            actual_adverse & ~predicted_adverse
        )

        group["false_alert"] = (
            ~actual_adverse & predicted_adverse
        )

        group["risk_underestimation"] = (
            group["predicted_risk"].map(SEVERITY)
            < group["actual_risk"].map(SEVERITY)
        )

        group["risk_overestimation"] = (
            group["predicted_risk"].map(SEVERITY)
            > group["actual_risk"].map(SEVERITY)
        )

        records.extend(
            group.to_dict("records")
        )

        metrics.append({
            "model": model,
            "threshold_scenario": scenario,
            "moderate_threshold": moderate,
            "high_threshold": high,
            "observations": len(group),
            "accuracy_pct":
                100 * group[
                    "correct_classification"
                ].mean(),
            "actual_adverse_events":
                int(actual_adverse.sum()),
            "predicted_adverse_events":
                int(predicted_adverse.sum()),
            "true_positive": tp,
            "true_negative": tn,
            "false_alerts": fp,
            "missed_adverse_events": fn,
            "adverse_recall_pct":
                100 * safe_divide(tp, tp + fn),
            "alert_precision_pct":
                100 * safe_divide(tp, tp + fp),
            "risk_underestimations":
                int(group["risk_underestimation"].sum()),
            "risk_overestimations":
                int(group["risk_overestimation"].sum())
        })

        matrix = pd.crosstab(
            group["actual_risk"],
            group["predicted_risk"]
        ).reindex(
            index=LEVELS,
            columns=LEVELS,
            fill_value=0
        )

        for actual_level in LEVELS:

            for predicted_level in LEVELS:

                confusion_records.append({
                    "model": model,
                    "threshold_scenario": scenario,
                    "actual_risk": actual_level,
                    "predicted_risk": predicted_level,
                    "count": int(
                        matrix.loc[
                            actual_level,
                            predicted_level
                        ]
                    )
                })

results = pd.DataFrame(records)
metrics = pd.DataFrame(metrics)
confusion = pd.DataFrame(confusion_records)

results.to_csv(
    OUTPUT / "early_warning_predictions.csv",
    index=False
)

metrics.to_csv(
    OUTPUT / "early_warning_metrics.csv",
    index=False
)

confusion.to_csv(
    OUTPUT / "early_warning_confusion_matrix.csv",
    index=False
)

primary = results[
    results["threshold_scenario"] == "primary"
]

selected = primary[
    primary["model"] == selected_model
].sort_values("forecast_month")

primary_metrics = metrics[
    metrics["threshold_scenario"] == "primary"
]

fig, ax = plt.subplots(figsize=(12, 5))

ax.plot(
    selected["forecast_month"],
    selected["actual_change_pct"],
    marker="o",
    label="Actual monthly change"
)

ax.plot(
    selected["forecast_month"],
    selected["forecast_change_pct"],
    marker="o",
    linestyle="--",
    label="AR(1) predicted change"
)

ax.axhline(
    -5,
    color="orange",
    linestyle="--",
    label="Moderate risk threshold"
)

ax.axhline(
    -10,
    color="red",
    linestyle="--",
    label="High risk threshold"
)

ax.axhline(
    0,
    color="gray",
    linewidth=0.8
)

ax.set_title(
    "Early Warning System - Test Period 2025"
)

ax.set_ylabel("Monthly change (%)")
ax.legend()
ax.grid(alpha=0.2)

fig.autofmt_xdate()
fig.tight_layout()

fig.savefig(
    OUTPUT / "early_warning_signals.png",
    dpi=150
)

plt.close(fig)

matrix = pd.crosstab(
    selected["actual_risk"],
    selected["predicted_risk"]
).reindex(
    index=LEVELS,
    columns=LEVELS,
    fill_value=0
)

fig, ax = plt.subplots(figsize=(6, 5))

im = ax.imshow(
    matrix.values,
    cmap="Blues"
)

ax.set_xticks(range(3), LEVELS)
ax.set_yticks(range(3), LEVELS)

ax.set_xlabel("Predicted risk")
ax.set_ylabel("Actual risk")

ax.set_title("AR(1) Risk Confusion Matrix")

for i in range(3):

    for j in range(3):

        ax.text(
            j,
            i,
            matrix.iloc[i, j],
            ha="center",
            va="center"
        )

fig.colorbar(im, ax=ax)
fig.tight_layout()

fig.savefig(
    OUTPUT / "early_warning_confusion_matrix.png",
    dpi=150
)

plt.close(fig)

print("\n=== EARLY WARNING SYSTEM ===")
print("Evaluation period: 2025")
print("Selected model:", selected_model)
print("Threshold optimization: NOT PERFORMED")

print("\n=== MONTHLY RISK CLASSIFICATION ===")

print(
    selected[[
        "forecast_month",
        "actual_change_pct",
        "forecast_change_pct",
        "actual_risk",
        "predicted_risk",
        "correct_classification"
    ]].round(4).to_string(index=False)
)

print("\n=== PRIMARY DECISION METRICS ===")

print(
    primary_metrics.round(4).to_string(index=False)
)

print("\n=== SELECTED MODEL CONFUSION MATRIX ===")

print(matrix.to_string())

print("\n=== THRESHOLD SENSITIVITY ===")

print(
    metrics[[
        "model",
        "threshold_scenario",
        "accuracy_pct",
        "missed_adverse_events",
        "false_alerts",
        "adverse_recall_pct"
    ]].round(4).to_string(index=False)
)

print("\nSelected model remains:", selected_model)
print("Model reselection: NOT PERFORMED")
print("All early warning results saved.")