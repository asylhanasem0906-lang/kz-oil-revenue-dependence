from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "outputs/monthly_v2"

plt.rcParams.update({
    "figure.dpi": 150,
    "font.size": 11,
    "axes.spines.top": False,
    "axes.spines.right": False
})


def save(fig, name):

    fig.tight_layout()

    fig.savefig(
        OUTPUT / name,
        dpi=200,
        bbox_inches="tight"
    )

    plt.close(fig)

    print("Saved:", name)


# 1. Historical target and sample splits

df = pd.read_csv(
    ROOT / "data/processed/monthly_v2_oil_risk_dataset.csv",
    parse_dates=["month"]
)

fig, ax = plt.subplots(figsize=(13, 6))

for split in ["train", "validation", "test"]:

    group = df[df["split"] == split]

    ax.plot(
        group["month"],
        group["oil_price_kzt_per_barrel"],
        label=split.capitalize()
    )

ax.set_title("Currency-Adjusted Brent Price: 2016–2026")
ax.set_ylabel("KZT per barrel")
ax.legend()
ax.grid(alpha=0.2)

save(fig, "summary_historical_dataset.png")


# 2. Validation ranking

ranking = pd.read_csv(
    OUTPUT / "validation_model_ranking.csv"
).sort_values("MAAL", ascending=False)

fig, ax = plt.subplots(figsize=(11, 8))

ax.barh(
    ranking["model"],
    ranking["MAAL"]
)

ax.set_title("Validation Performance: 16 Models")
ax.set_xlabel("MAAL — lower is better")
ax.grid(axis="x", alpha=0.2)

save(fig, "summary_validation_ranking.png")


# 3. Test forecasts

test = pd.read_csv(
    OUTPUT / "test_forecasts.csv",
    parse_dates=["forecast_month"]
)

fig, ax = plt.subplots(figsize=(12, 6))

selected = test[
    test["model"] == "M05_AR1"
].sort_values("forecast_month")

ax.plot(
    selected["forecast_month"],
    selected["actual"],
    marker="o",
    linewidth=2.5,
    label="Actual"
)

for model, group in test.groupby("model"):

    group = group.sort_values("forecast_month")

    ax.plot(
        group["forecast_month"],
        group["forecast"],
        marker=".",
        linestyle="--",
        label=model
    )

ax.set_title("Final Reality Check: January–October 2026")
ax.set_ylabel("KZT per barrel")
ax.legend()
ax.grid(alpha=0.2)

save(fig, "summary_test_forecasts.png")


# 4. Adaptive prediction intervals

intervals = pd.read_csv(
    OUTPUT / "test_prediction_intervals.csv",
    parse_dates=["forecast_month"]
)

adaptive = intervals[
    intervals["method"] == "Volatility_Adjusted"
].sort_values("forecast_month")

fig, ax = plt.subplots(figsize=(12, 6))

ax.fill_between(
    adaptive["forecast_month"],
    adaptive["lower_80"],
    adaptive["upper_80"],
    alpha=0.2,
    label="80% adaptive prediction interval"
)

ax.plot(
    adaptive["forecast_month"],
    adaptive["actual"],
    marker="o",
    label="Actual"
)

ax.plot(
    adaptive["forecast_month"],
    adaptive["forecast"],
    linestyle="--",
    label="AR1 forecast"
)

ax.set_title("Adaptive Prediction Intervals: Final Test")
ax.set_ylabel("KZT per barrel")
ax.legend()
ax.grid(alpha=0.2)

save(fig, "summary_adaptive_intervals.png")


# 5. Coverage comparison

coverage = pd.read_csv(
    OUTPUT / "test_interval_metrics.csv"
)

fig, ax = plt.subplots(figsize=(8, 5))

ax.bar(
    coverage["method"],
    coverage["empirical_coverage_pct"]
)

ax.axhline(
    80,
    linestyle="--",
    label="Nominal coverage"
)

ax.set_ylim(0, 100)
ax.set_ylabel("Coverage (%)")
ax.set_title("Prediction Interval Coverage")
ax.legend()

save(fig, "summary_interval_coverage.png")


# 6. Warning policy comparison

warnings = pd.read_csv(
    OUTPUT / "test_warning_metrics.csv"
).sort_values(
    "total_warning_loss",
    ascending=False
)

fig, ax = plt.subplots(figsize=(10, 6))

ax.barh(
    warnings["method"],
    warnings["total_warning_loss"]
)

ax.set_xlabel("Total warning loss — lower is better")
ax.set_title("Early Warning: Final Test Comparison")
ax.grid(axis="x", alpha=0.2)

save(fig, "summary_warning_performance.png")


# 7. Historical window comparison

versions = pd.read_csv(
    OUTPUT / "v1_v2_common_period_metrics.csv"
)

fig, ax = plt.subplots(figsize=(10, 6))

versions.set_index("version")[
    ["MAE", "RMSE", "MAAL"]
].plot(
    kind="bar",
    ax=ax,
    rot=0
)

ax.set_ylabel("Forecast loss")
ax.set_title("Effect of Historical Sample Expansion")
ax.grid(axis="y", alpha=0.2)

save(fig, "summary_version_comparison.png")

print("\n=== VISUALIZATION SUMMARY ===")
print("Seven summary charts created.")
print("Model reselection: NOT PERFORMED")