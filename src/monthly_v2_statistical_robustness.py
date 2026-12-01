from pathlib import Path

import numpy as np
import pandas as pd

from scipy.stats import t, binomtest

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "outputs/monthly_v2"

points = pd.read_csv(
    OUTPUT / "test_forecasts.csv"
)

intervals = pd.read_csv(
    OUTPUT / "test_prediction_intervals.csv"
)

alerts = pd.read_csv(
    OUTPUT / "test_warning_predictions.csv"
)


def dm_hln(differences):

    d = np.asarray(
        differences,
        dtype=float
    )

    n = len(d)

    assert n > 1
    assert np.isfinite(d).all()

    mean_difference = d.mean()

    variance = np.mean(
        (d - mean_difference) ** 2
    )

    if variance <= 0:
        return mean_difference, np.nan, np.nan

    statistic = (
        mean_difference
        / np.sqrt(variance / n)
    )

    statistic *= np.sqrt(
        (n - 1) / n
    )

    p_value = 2 * t.sf(
        abs(statistic),
        df=n - 1
    )

    return (
        mean_difference,
        statistic,
        p_value
    )


point_results = []

selected = points[
    points["model"] == "M05_AR1"
]

for benchmark in [
    "M01_Naive",
    "M02_Seasonal_Naive"
]:

    comparison = points[
        points["model"] == benchmark
    ]

    merged = selected.merge(
        comparison,
        on="forecast_month",
        suffixes=("_selected", "_benchmark"),
        validate="one_to_one"
    )

    assert len(merged) == 10

    for metric, column in [
        ("MAE", "absolute_error"),
        ("MSE", "squared_error"),
        ("MAAL", "asymmetric_loss")
    ]:

        differences = (
            merged[f"{column}_selected"]
            - merged[f"{column}_benchmark"]
        )

        mean_diff, statistic, p_value = (
            dm_hln(differences)
        )

        point_results.append({
            "selected_model": "M05_AR1",
            "benchmark": benchmark,
            "loss": metric,
            "observations": len(merged),
            "mean_loss_difference": mean_diff,
            "DM_HLN_statistic": statistic,
            "p_value": p_value,
            "significant_5pct": (
                p_value < 0.05
                if np.isfinite(p_value)
                else None
            )
        })

point_results = pd.DataFrame(
    point_results
)

coverage_results = []

for method, group in intervals.groupby(
    "method"
):

    n = len(group)

    covered = int(
        group["covered"].sum()
    )

    test = binomtest(
        covered,
        n,
        p=0.80,
        alternative="two-sided"
    )

    ci = test.proportion_ci(
        confidence_level=0.95,
        method="exact"
    )

    coverage_results.append({
        "method": method,
        "observations": n,
        "covered": covered,
        "coverage_pct": covered / n * 100,
        "nominal_coverage_pct": 80.0,
        "exact_binomial_p_value": test.pvalue,
        "CI95_lower_pct": ci.low * 100,
        "CI95_upper_pct": ci.high * 100
    })

coverage_results = pd.DataFrame(
    coverage_results
)

adaptive = intervals[
    intervals["method"] == "Volatility_Adjusted"
]

empirical = intervals[
    intervals["method"] == "Empirical"
]

merged = adaptive.merge(
    empirical,
    on="forecast_month",
    suffixes=("_adaptive", "_empirical"),
    validate="one_to_one"
)

assert len(merged) == 10

differences = (
    merged["interval_score_adaptive"]
    - merged["interval_score_empirical"]
)

mean_diff, statistic, p_value = (
    dm_hln(differences)
)

interval_results = pd.DataFrame([{
    "selected_method": "Volatility_Adjusted",
    "benchmark": "Empirical",
    "observations": len(merged),
    "mean_score_difference": mean_diff,
    "DM_HLN_statistic": statistic,
    "p_value": p_value,
    "significant_5pct": (
        p_value < 0.05
        if np.isfinite(p_value)
        else None
    )
}])

warning_results = []

baseline = alerts[
    alerts["method"] == "W02_Always_Alert"
]

for method in alerts["method"].unique():

    if method == "W02_Always_Alert":
        continue

    candidate = alerts[
        alerts["method"] == method
    ]

    merged = candidate.merge(
        baseline,
        on="forecast_month",
        suffixes=("_candidate", "_baseline"),
        validate="one_to_one"
    )

    assert len(merged) == 10

    assert (
        merged["actual_event_candidate"]
        == merged["actual_event_baseline"]
    ).all()

    candidate_correct = (
        merged["predicted_alert_candidate"]
        == merged["actual_event_candidate"]
    )

    baseline_correct = (
        merged["predicted_alert_baseline"]
        == merged["actual_event_baseline"]
    )

    b = int(
        (
            candidate_correct
            & ~baseline_correct
        ).sum()
    )

    c = int(
        (
            ~candidate_correct
            & baseline_correct
        ).sum()
    )

    discordant = b + c

    p_value = (
        binomtest(
            b,
            discordant,
            p=0.5
        ).pvalue
        if discordant > 0
        else 1.0
    )

    warning_results.append({
        "candidate": method,
        "baseline": "W02_Always_Alert",
        "observations": len(merged),
        "candidate_correct_only": b,
        "baseline_correct_only": c,
        "discordant_pairs": discordant,
        "exact_McNemar_p_value": p_value,
        "candidate_warning_loss": (
            merged["warning_loss_candidate"].sum()
        ),
        "baseline_warning_loss": (
            merged["warning_loss_baseline"].sum()
        )
    })

warning_results = pd.DataFrame(
    warning_results
)

point_results.to_csv(
    OUTPUT / "forecast_accuracy_significance.csv",
    index=False
)

coverage_results.to_csv(
    OUTPUT / "prediction_interval_reliability.csv",
    index=False
)

interval_results.to_csv(
    OUTPUT / "interval_score_significance.csv",
    index=False
)

warning_results.to_csv(
    OUTPUT / "warning_accuracy_significance.csv",
    index=False
)

print("=== POINT FORECAST SIGNIFICANCE ===")

print(
    point_results.round(4).to_string(
        index=False
    )
)

print("\n=== INTERVAL COVERAGE RELIABILITY ===")

print(
    coverage_results.round(4).to_string(
        index=False
    )
)

print("\n=== INTERVAL SCORE SIGNIFICANCE ===")

print(
    interval_results.round(4).to_string(
        index=False
    )
)

print("\n=== WARNING ACCURACY SIGNIFICANCE ===")

print(
    warning_results.round(4).to_string(
        index=False
    )
)

print("\nAll statistical tests are exploratory.")
print("Model reselection: NOT PERFORMED")
print("Results saved successfully.")