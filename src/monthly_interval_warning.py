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

assert selection["selection_status"] == "frozen"

test = pd.read_csv(
    OUTPUT / "test_forecasts.csv"
)

intervals = pd.read_csv(
    OUTPUT / "test_prediction_intervals.csv"
)

df = test.merge(
    intervals[[
        "model",
        "forecast_month",
        "lower_80",
        "upper_80"
    ]],
    on=["model", "forecast_month"],
    validate="one_to_one"
)

assert len(df) == len(test) == len(intervals)
assert (df["previous_actual"] > 0).all()

df["forecast_month"] = pd.to_datetime(
    df["forecast_month"]
)

df["lower_change_pct"] = 100 * (
    df["lower_80"] / df["previous_actual"] - 1
)

df["upper_change_pct"] = 100 * (
    df["upper_80"] / df["previous_actual"] - 1
)


def classify(change):

    if change <= -10 + 1e-9:
        return "HIGH"

    if change <= -5 + 1e-9:
        return "MODERATE"

    return "LOW"


df["actual_risk"] = (
    df["actual_change_pct"].apply(classify)
)

df["point_risk"] = (
    df["forecast_change_pct"].apply(classify)
)

df["interval_risk"] = (
    df["lower_change_pct"].apply(classify)
)

LEVELS = ["LOW", "MODERATE", "HIGH"]

SEVERITY = {
    "LOW": 0,
    "MODERATE": 1,
    "HIGH": 2
}

records = []
confusion_records = []

for model, group in df.groupby("model"):

    assert len(group) == 12

    for method, column in [
        ("Point-based", "point_risk"),
        ("Interval-based", "interval_risk")
    ]:

        actual = group["actual_risk"]
        predicted = group[column]

        actual_adverse = actual != "LOW"
        predicted_adverse = predicted != "LOW"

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

        recall = (
            tp / (tp + fn)
            if tp + fn else np.nan
        )

        precision = (
            tp / (tp + fp)
            if tp + fp else np.nan
        )

        f1 = (
            2 * tp / (2 * tp + fp + fn)
            if 2 * tp + fp + fn else np.nan
        )

        specificity = (
            tn / (tn + fp)
            if tn + fp else np.nan
        )

        records.append({
            "model": model,
            "method": method,
            "observations": len(group),
            "accuracy_pct":
                100 * (actual == predicted).mean(),
            "binary_accuracy_pct":
                100 * (tp + tn) / len(group),
            "balanced_accuracy_pct":
                100 * (recall + specificity) / 2,
            "adverse_recall_pct": 100 * recall,
            "precision_pct": 100 * precision,
            "f1_score": f1,
            "specificity_pct": 100 * specificity,
            "detected_adverse_events": tp,
            "missed_adverse_events": fn,
            "false_alerts": fp,
            "total_alerts": tp + fp,
            "risk_underestimations": int(
                (
                    predicted.map(SEVERITY)
                    < actual.map(SEVERITY)
                ).sum()
            )
        })

        matrix = pd.crosstab(
            actual,
            predicted
        ).reindex(
            index=LEVELS,
            columns=LEVELS,
            fill_value=0
        )

        for a in LEVELS:

            for p in LEVELS:

                confusion_records.append({
                    "model": model,
                    "method": method,
                    "actual_risk": a,
                    "predicted_risk": p,
                    "count": int(matrix.loc[a, p])
                })

metrics = pd.DataFrame(records)

confusion = pd.DataFrame(confusion_records)

df.to_csv(
    OUTPUT / "interval_warning_predictions.csv",
    index=False
)

metrics.to_csv(
    OUTPUT / "interval_warning_metrics.csv",
    index=False
)

confusion.to_csv(
    OUTPUT / "interval_warning_confusion.csv",
    index=False
)

selected = df[
    df["model"] == selected_model
].sort_values("forecast_month")

selected_metrics = metrics[
    metrics["model"] == selected_model
]

fig, ax = plt.subplots(figsize=(12, 6))

ax.plot(
    selected["forecast_month"],
    selected["actual_change_pct"],
    marker="o",
    label="Actual change"
)

ax.plot(
    selected["forecast_month"],
    selected["forecast_change_pct"],
    marker="o",
    linestyle="--",
    label="Point forecast"
)

ax.plot(
    selected["forecast_month"],
    selected["lower_change_pct"],
    marker="s",
    linestyle="--",
    label="Lower prediction bound"
)

ax.fill_between(
    selected["forecast_month"],
    selected["lower_change_pct"],
    selected["upper_change_pct"],
    alpha=0.15,
    label="80% prediction interval"
)

ax.axhline(
    -5,
    color="orange",
    linestyle="--",
    label="Moderate risk"
)

ax.axhline(
    -10,
    color="red",
    linestyle="--",
    label="High risk"
)

ax.axhline(
    0,
    color="gray",
    linewidth=0.8
)

ax.set_title(
    "Uncertainty-Aware Early Warning System"
)

ax.set_ylabel("Monthly change (%)")
ax.legend()
ax.grid(alpha=0.2)

fig.autofmt_xdate()
fig.tight_layout()

fig.savefig(
    OUTPUT / "interval_warning_comparison.png",
    dpi=150
)

plt.close(fig)

print("\n=== INTERVAL-BASED EARLY WARNING ===")

print("Selected model:", selected_model)

print("\n=== MONTHLY RISK COMPARISON ===")

print(
    selected[[
        "forecast_month",
        "actual_change_pct",
        "forecast_change_pct",
        "lower_change_pct",
        "actual_risk",
        "point_risk",
        "interval_risk"
    ]].round(4).to_string(index=False)
)

print("\n=== SELECTED MODEL PERFORMANCE ===")

print(
    selected_metrics.round(4).to_string(index=False)
)

print("\n=== ALL MODELS COMPARISON ===")

print(
    metrics[[
        "model",
        "method",
        "accuracy_pct",
        "balanced_accuracy_pct",
        "adverse_recall_pct",
        "precision_pct",
        "f1_score",
        "missed_adverse_events",
        "false_alerts"
    ]].round(4).to_string(index=False)
)

print("\n=== EXPLORATORY ANALYSIS NOTICE ===")

print(
    "The interval-based warning rule was "
    "introduced after reviewing the original test."
)

print(
    "Results are exploratory and require "
    "evaluation on new unseen data."
)

print(
    "Lower-bound warnings indicate potential "
    "downside exposure, not event probabilities."
)

print(
    "No model reselection or threshold "
    "optimization was performed."
)

print("\nAll interval warning results saved.")