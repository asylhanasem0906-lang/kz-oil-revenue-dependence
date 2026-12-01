from pathlib import Path
import json
import numpy as np
import pandas as pd

from scipy.stats import t, binomtest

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

models = list(dict.fromkeys([
    selected_model,
    "M01_Naive",
    "M02_Seasonal_Naive"
]))

ALPHA = 0.05
HORIZON = 1


def dm_test(loss_model, loss_benchmark):

    loss_model = np.asarray(
        loss_model, dtype=float
    )

    loss_benchmark = np.asarray(
        loss_benchmark, dtype=float
    )

    assert len(loss_model) == len(loss_benchmark)
    assert np.isfinite(loss_model).all()
    assert np.isfinite(loss_benchmark).all()

    d = loss_model - loss_benchmark

    n = len(d)

    assert n > 1

    mean_difference = np.mean(d)

    centered = d - mean_difference

    long_run_variance = np.mean(
        centered ** 2
    )

    for lag in range(1, HORIZON):

        covariance = np.sum(
            centered[lag:] * centered[:-lag]
        ) / n

        long_run_variance += 2 * covariance

    if long_run_variance <= 0:

        return mean_difference, np.nan, np.nan

    dm = mean_difference / np.sqrt(
        long_run_variance / n
    )

    correction = np.sqrt(
        (
            n + 1
            - 2 * HORIZON
            + HORIZON * (HORIZON - 1) / n
        ) / n
    )

    dm_hln = dm * correction

    p_value = 2 * t.sf(
        abs(dm_hln),
        df=n - 1
    )

    return mean_difference, dm_hln, p_value


loss_functions = {
    "MAE": "absolute_error",
    "MSE": "squared_error",
    "MAAL": "asymmetric_loss"
}

dm_records = []

for benchmark in [
    "M01_Naive",
    "M02_Seasonal_Naive"
]:

    if benchmark == selected_model:
        continue

    selected = test[
        test["model"] == selected_model
    ]

    baseline = test[
        test["model"] == benchmark
    ]

    paired = selected.merge(
        baseline,
        on="forecast_month",
        suffixes=("_model", "_benchmark"),
        validate="one_to_one"
    )

    assert len(paired) == 12

    assert np.allclose(
        paired["actual_model"],
        paired["actual_benchmark"]
    )

    for metric, column in loss_functions.items():

        difference, statistic, p_value = dm_test(
            paired[f"{column}_model"],
            paired[f"{column}_benchmark"]
        )

        if np.isnan(p_value):

            conclusion = "Test undefined"

        elif p_value < ALPHA:

            if difference > 0:

                conclusion = (
                    "Selected model has higher loss"
                )

            else:

                conclusion = (
                    "Selected model has lower loss"
                )

        else:

            conclusion = (
                "No statistically significant "
                "difference detected"
            )

        dm_records.append({
            "selected_model": selected_model,
            "benchmark": benchmark,
            "loss_metric": metric,
            "observations": len(paired),
            "forecast_horizon": HORIZON,
            "mean_loss_difference": difference,
            "dm_hln_statistic": statistic,
            "p_value": p_value,
            "alpha": ALPHA,
            "conclusion": conclusion
        })

dm_results = pd.DataFrame(dm_records)

dm_results.to_csv(
    OUTPUT / "forecast_accuracy_significance.csv",
    index=False
)

coverage_records = []

for model in models:

    group = intervals[
        intervals["model"] == model
    ].copy()

    n = len(group)

    assert n == 12

    covered = (
        (group["actual"] >= group["lower_80"])
        &
        (group["actual"] <= group["upper_80"])
    )

    k = int(covered.sum())

    result = binomtest(
        k,
        n,
        p=0.80,
        alternative="two-sided"
    )

    confidence_interval = result.proportion_ci(
        confidence_level=0.95,
        method="exact"
    )

    coverage_records.append({
        "model": model,
        "observations": n,
        "covered_count": k,
        "nominal_coverage_pct": 80.0,
        "empirical_coverage_pct": 100 * k / n,
        "coverage_gap_pp": 100 * k / n - 80,
        "coverage_ci_lower_pct":
            100 * confidence_interval.low,
        "coverage_ci_upper_pct":
            100 * confidence_interval.high,
        "binomial_p_value": result.pvalue,
        "reject_nominal_coverage":
            result.pvalue < ALPHA,
        "mean_interval_width":
            (
                group["upper_80"]
                - group["lower_80"]
            ).mean()
    })

coverage_results = pd.DataFrame(
    coverage_records
)

coverage_results.to_csv(
    OUTPUT / "prediction_interval_reliability.csv",
    index=False
)

print("\n=== STATISTICAL ROBUSTNESS ===")

print("Selected model:", selected_model)
print("Significance level:", ALPHA)
print("Test observations: 12")

print("\n=== FORECAST ACCURACY SIGNIFICANCE ===")

print(
    dm_results[[
        "benchmark",
        "loss_metric",
        "mean_loss_difference",
        "dm_hln_statistic",
        "p_value",
        "conclusion"
    ]].round(4).to_string(index=False)
)

print("\n=== PREDICTION INTERVAL RELIABILITY ===")

print(
    coverage_results.round(4).to_string(
        index=False
    )
)

print("\n=== METHODOLOGICAL CAUTIONS ===")

print(
    "1. Positive loss difference means the "
    "selected model has higher forecast loss."
)

print(
    "2. Failure to reject equal predictive "
    "accuracy does not establish equivalence."
)

print(
    "3. The test sample is small; "
    "statistical power is limited."
)

print(
    "4. Binomial coverage inference assumes "
    "independent coverage indicators."
)

print(
    "5. Dependence may arise from expanding "
    "estimation and interval calibration."
)

print(
    "6. These are exploratory post-test checks."
)

print(
    "7. Multiple comparisons are not adjusted."
)

print(
    "8. No model reselection or interval "
    "optimization is performed."
)

print("\nSelected model remains:", selected_model)

print("All statistical robustness results saved.")