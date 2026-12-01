from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json

import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "outputs/monthly_v2"

FREEZE = OUTPUT / "system_selection.json"

if FREEZE.exists():
    raise FileExistsError(
        "V2 system is already frozen"
    )


def sha256_file(path):
    return hashlib.sha256(
        path.read_bytes()
    ).hexdigest()


def clean_record(row):
    result = {}

    for key, value in row.to_dict().items():

        if pd.isna(value):
            result[key] = None

        elif isinstance(value, np.generic):
            result[key] = value.item()

        else:
            result[key] = value

    return result


with open(
    OUTPUT / "point_model_selection.json",
    encoding="utf-8"
) as file:

    point_selection = json.load(file)

for name, expected_hash in point_selection[
    "file_hashes_sha256"
].items():

    if sha256_file(ROOT / name) != expected_hash:

        raise RuntimeError(
            f"Frozen file changed: {name}"
        )

interval_ranking = pd.read_csv(
    OUTPUT / "validation_interval_metrics.csv"
)

warning_ranking = pd.read_csv(
    OUTPUT / "validation_warning_ranking.csv"
)

assert len(interval_ranking) == 2

assert (
    interval_ranking["observations"] == 36
).all()

assert warning_ranking["eligible"].all()

assert (
    warning_ranking["observations"] == 36
).all()

interval_ranking = interval_ranking.sort_values(
    [
        "mean_interval_score",
        "simplicity_rank"
    ]
)

warning_ranking = warning_ranking.sort_values(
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

interval = interval_ranking.iloc[0]

warning = warning_ranking.iloc[0]

files_to_hash = list(
    point_selection["file_hashes_sha256"]
)

files_to_hash += [
    "requirements.txt",
    "src/monthly_v2_intervals.py",
    "src/monthly_v2_early_warning.py",
    "src/monthly_v2_freeze_system.py",
    "outputs/monthly_v2/point_model_selection.json",
    "outputs/monthly_v2/validation_prediction_intervals.csv",
    "outputs/monthly_v2/interval_calibration_errors.csv",
    "outputs/monthly_v2/validation_interval_metrics.csv",
    "outputs/monthly_v2/validation_warning_predictions.csv",
    "outputs/monthly_v2/validation_warning_metrics.csv",
    "outputs/monthly_v2/validation_warning_ranking.csv",
    "outputs/monthly_v2/validation_logistic_diagnostics.csv"
]

files_to_hash = list(
    dict.fromkeys(files_to_hash)
)

record = {
    "version": "V2",
    "selection_status": "system_frozen",
    "created_at_utc": datetime.now(
        timezone.utc
    ).isoformat(),

    "target": "oil_price_kzt_per_barrel",
    "forecast_horizon_months": 1,

    "training_period": "2016-01 to 2022-12",
    "validation_period": "2023-01 to 2025-12",
    "test_period": "2026-01 to 2026-10",

    "evaluation_type": "pseudo-out-of-sample",

    "selected_point_model": point_selection[
        "selected_model"
    ],

    "best_point_baseline": point_selection[
        "best_baseline"
    ],

    "point_model_validation_metrics":
        point_selection["selected_model_metrics"],

    "point_baseline_validation_metrics":
        point_selection["baseline_metrics"],

    "point_MAAL_improvement_pct":
        point_selection["MAAL_improvement_pct"],

    "selected_interval_method": str(
        interval["method"]
    ),

    "interval_validation_metrics":
        clean_record(interval),

    "nominal_interval_coverage": 0.80,

    "selected_warning_method": str(
        warning["method"]
    ),

    "warning_validation_metrics":
        clean_record(warning),

    "adverse_event_threshold_pct": -5.0,
    "severe_event_threshold_pct": -10.0,

    "missed_event_cost": 3,
    "false_alarm_cost": 1,

    "warning_discrimination_demonstrated": False,

    "warning_limitation": (
        "No candidate warning method outperformed "
        "the Always Alert baseline on validation. "
        "The selected policy does not discriminate "
        "between adverse and non-adverse months."
    ),

    "reestimation_strategy": "expanding_window",

    "test_evaluation_performed": False,
    "test_reselection_allowed": False,

    "file_hashes_sha256": {
        name: sha256_file(ROOT / name)
        for name in files_to_hash
    }
}

with FREEZE.open(
    "x",
    encoding="utf-8"
) as file:

    json.dump(
        record,
        file,
        indent=4,
        ensure_ascii=False,
        allow_nan=False
    )

print("=== V2 FINAL SYSTEM FREEZE ===")

print(
    "Point model:",
    record["selected_point_model"]
)

print(
    "Interval method:",
    record["selected_interval_method"]
)

print(
    "Warning method:",
    record["selected_warning_method"]
)

print(
    "Point MAAL improvement:",
    round(
        record["point_MAAL_improvement_pct"],
        4
    ),
    "%"
)

print(
    "Interval MIS improvement:",
    round(
        float(interval["MIS_improvement_pct"]),
        4
    ),
    "%"
)

print(
    "Warning loss:",
    warning["total_warning_loss"]
)

print(
    "Warning discrimination demonstrated:",
    record["warning_discrimination_demonstrated"]
)

print(
    "Files hashed:",
    len(files_to_hash)
)

print("\nSystem selection frozen.")
print("Final test evaluation: NOT PERFORMED")
print("Test reselection allowed: FALSE")
print("Saved to:", FREEZE)