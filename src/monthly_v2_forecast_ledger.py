from pathlib import Path
import json
import hashlib
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs/monthly_v2"

with open(OUT / "system_selection.json", encoding="utf-8") as f:
    system = json.load(f)

selected_model = system["selected_point_model"]
selected_interval = system["selected_interval_method"]

validation = pd.read_csv(
    OUT / "validation_forecasts_all_models.csv"
)

test = pd.read_csv(
    OUT / "test_forecasts.csv"
)

final = pd.read_csv(
    OUT / "final_forecasts.csv"
)

validation_intervals = pd.read_csv(
    OUT / "validation_prediction_intervals.csv"
)

test_intervals = pd.read_csv(
    OUT / "test_prediction_intervals.csv"
)

assert len(validation) == 576
assert len(test) == 30
assert len(final) == 3

interval_columns = [
    "model",
    "forecast_month",
    "method",
    "calibration_observations",
    "lower_80",
    "upper_80",
    "covered",
    "interval_score"
]


def prepare_historical(df, intervals, stage, source):

    df = df.copy()

    intervals = intervals.loc[
        intervals["method"] == selected_interval,
        interval_columns
    ].copy()

    intervals = intervals.rename(
        columns={"method": "interval_method"}
    )

    df = df.merge(
        intervals,
        on=["model", "forecast_month"],
        how="left",
        validate="one_to_one"
    )

    df["stage"] = stage
    df["source_file"] = source

    df["forecast_month"] = pd.to_datetime(
        df["forecast_month"]
    )

    df["last_observed_month"] = (
        df["forecast_month"] - pd.DateOffset(months=1)
    )

    df["simulated_origin_period_end"] = (
        df["forecast_month"] - pd.Timedelta(days=1)
    )

    df["forecast_status"] = "RETROSPECTIVE_PSEUDO_OOS"
    df["evaluation_type"] = "pseudo-out-of-sample"
    df["actual_status"] = "AVAILABLE_IN_DATASET"

    if stage == "validation":

        df["role"] = np.where(
            df["model"] == selected_model,
            "Selected_Ex_Post",
            np.where(
                df["model"].isin([
                    "M01_Naive",
                    "M02_Seasonal_Naive"
                ]),
                "Benchmark",
                "Candidate"
            )
        )

    return df


validation = prepare_historical(
    validation,
    validation_intervals,
    "validation",
    "validation_forecasts_all_models.csv"
)

test = prepare_historical(
    test,
    test_intervals,
    "test",
    "test_forecasts.csv"
)

final["forecast_month"] = pd.to_datetime(
    final["forecast_month"]
)

final["last_observed_month"] = pd.to_datetime(
    final["last_observed_month"]
)

final["simulated_origin_period_end"] = (
    final["forecast_month"] - pd.Timedelta(days=1)
)

final["stage"] = "final_forecast"
final["source_file"] = "final_forecasts.csv"

final["forecast_status"] = (
    "POST_SAMPLE_FORECAST_NOT_PROSPECTIVE_VERIFIED"
)

final["evaluation_type"] = (
    "post-sample forecast from available snapshot"
)

final["actual_status"] = "NOT_IN_FROZEN_DATASET"

final["calibration_observations"] = np.where(
    final["model"] == selected_model,
    94,
    np.nan
)

ledger = pd.concat(
    [validation, test, final],
    ignore_index=True
)

ledger["horizon_months"] = 1
ledger["actual_issue_timestamp"] = ""
ledger["historical_availability_verified"] = False
ledger["historical_vintage_verified"] = False
ledger["prospective_forecast_verified"] = False

ledger["availability_status"] = "UNVERIFIED"

ledger["source_sha256"] = ledger["source_file"].map(
    lambda name: hashlib.sha256(
        (OUT / name).read_bytes()
    ).hexdigest()
)

ledger["notes"] = np.where(
    ledger["stage"] == "final_forecast",
    "Forecast beyond the frozen dataset; "
    "not verified as issued before the target period.",
    "Historical simulation; simulated origin is not "
    "an actual forecast issuance timestamp."
)

ledger = ledger.sort_values(
    ["forecast_month", "model"]
).reset_index(drop=True)

ledger.insert(
    0,
    "forecast_id",
    [
        f"V2-{i:04d}"
        for i in range(1, len(ledger) + 1)
    ]
)

columns = [
    "forecast_id",
    "stage",
    "model",
    "role",
    "forecast_month",
    "last_observed_month",
    "simulated_origin_period_end",
    "actual_issue_timestamp",
    "horizon_months",
    "training_observations",
    "previous_actual",
    "forecast",
    "actual",
    "error",
    "absolute_error",
    "squared_error",
    "asymmetric_loss",
    "actual_change_pct",
    "forecast_change_pct",
    "interval_method",
    "calibration_observations",
    "lower_80",
    "upper_80",
    "covered",
    "interval_score",
    "point_risk",
    "downside_risk",
    "warning_policy",
    "warning_alert",
    "forecast_status",
    "actual_status",
    "evaluation_type",
    "availability_status",
    "historical_availability_verified",
    "historical_vintage_verified",
    "prospective_forecast_verified",
    "source_file",
    "source_sha256",
    "notes"
]

ledger = ledger[columns]

assert len(ledger) == 609
assert ledger["forecast_id"].is_unique

assert not ledger.duplicated(
    ["stage", "model", "forecast_month"]
).any()

assert (
    ledger["last_observed_month"]
    < ledger["forecast_month"]
).all()

historical = ledger[
    ledger["stage"] != "final_forecast"
]

assert len(historical) == 606

assert historical["actual"].notna().all()

assert np.allclose(
    historical["forecast"] - historical["actual"],
    historical["error"]
)

assert ledger.loc[
    ledger["stage"] == "final_forecast",
    "actual"
].isna().all()

assert ledger["lower_80"].notna().sum() == 47

with_intervals = ledger[
    ledger["lower_80"].notna()
]

assert (
    with_intervals["lower_80"]
    <= with_intervals["upper_80"]
).all()

output = ROOT / "ledger.csv"

ledger.to_csv(
    output,
    index=False,
    encoding="utf-8-sig",
    date_format="%Y-%m-%d"
)

print("=== V2 FORECAST LEDGER ===")

print("\nTotal forecasts:", len(ledger))

print("\nForecasts by stage:")
print(ledger["stage"].value_counts())

print("\nForecast status:")
print(ledger["forecast_status"].value_counts())

print("\nForecasts with actuals:")
print(ledger["actual"].notna().sum())

print("\nForecasts with prediction intervals:")
print(ledger["lower_80"].notna().sum())

print("\nProspective verified forecasts:")
print(ledger["prospective_forecast_verified"].sum())

print("\nFinal forecast records:")

print(
    ledger.loc[
        ledger["stage"] == "final_forecast",
        [
            "model",
            "forecast_month",
            "forecast",
            "lower_80",
            "upper_80",
            "forecast_status"
        ]
    ].to_string(index=False)
)

print("\nAll integrity checks passed.")
print("Saved:", output)