from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "outputs/monthly_v2"

SELECTION = OUTPUT / "point_model_selection.json"

if SELECTION.exists():
    raise FileExistsError(
        "Point model selection is already frozen"
    )

ranking = pd.read_csv(
    OUTPUT / "validation_model_ranking.csv"
)

assert len(ranking) == 16
assert ranking["eligible"].all()
assert (ranking["observations"] == 36).all()
assert not ranking["model"].duplicated().any()

assert np.isfinite(
    ranking[["MAE", "RMSE", "MAAL", "bias"]]
    .to_numpy()
).all()

ranking = ranking.sort_values(
    ["MAAL", "MAE", "RMSE", "simplicity_rank"]
).reset_index(drop=True)

benchmarks = ranking[
    ranking["model"].isin([
        "M01_Naive",
        "M02_Seasonal_Naive"
    ])
]

assert len(benchmarks) == 2

best_baseline = benchmarks.iloc[0]
candidate = ranking.iloc[0]

if candidate["MAAL"] >= best_baseline["MAAL"]:
    selected = best_baseline
else:
    selected = candidate

def extract_metrics(row):

    return {
        "observations": int(row["observations"]),
        "MAE": float(row["MAE"]),
        "RMSE": float(row["RMSE"]),
        "MAAL": float(row["MAAL"]),
        "bias": float(row["bias"])
    }

def sha256_file(path):

    return hashlib.sha256(
        path.read_bytes()
    ).hexdigest()

files_to_hash = [
    "PREREGISTRATION_V2.md",
    "src/monthly_v2_models.py",
    "src/monthly_v2_backtest.py",
    "src/monthly_v2_select_point_model.py",
    "data/processed/monthly_v2_oil_risk_dataset.csv",
    "outputs/monthly_v2/validation_model_ranking.csv",
    "outputs/monthly_v2/validation_forecasts_all_models.csv"
]

record = {
    "version": "V2",
    "selection_status": "point_model_frozen",
    "created_at_utc": datetime.now(
        timezone.utc
    ).isoformat(),
    "target": "oil_price_kzt_per_barrel",
    "forecast_horizon_months": 1,
    "training_period": "2016-01 to 2022-12",
    "validation_period": "2023-01 to 2025-12",
    "test_period": "2026-01 to 2026-10",
    "evaluation_type": "pseudo-out-of-sample",
    "selection_metric": "MAAL",
    "overprediction_weight": 2,
    "underprediction_weight": 1,
    "selected_model": str(selected["model"]),
    "selected_model_metrics": extract_metrics(
        selected
    ),
    "best_baseline": str(best_baseline["model"]),
    "baseline_metrics": extract_metrics(
        best_baseline
    ),
    "MAAL_improvement_pct": float(
        (
            1 - selected["MAAL"]
            / best_baseline["MAAL"]
        ) * 100
    ),
    "reestimation_strategy": "expanding_window",
    "test_evaluation_performed": False,
    "test_reselection_allowed": False,
    "interval_selection_status": "pending",
    "warning_selection_status": "pending",
    "file_hashes_sha256": {
        name: sha256_file(ROOT / name)
        for name in files_to_hash
    }
}

with SELECTION.open(
    "x",
    encoding="utf-8"
) as file:

    json.dump(
        record,
        file,
        indent=4,
        ensure_ascii=False
    )

print("=== V2 POINT MODEL SELECTION ===")
print("Selected model:", record["selected_model"])
print("Best baseline:", record["best_baseline"])

print("\nSelected model metrics:")

for name, value in record[
    "selected_model_metrics"
].items():

    print(f"{name}: {value:.4f}")

print(
    "\nMAAL improvement:",
    round(record["MAAL_improvement_pct"], 4),
    "%"
)

print("\nPoint model selection frozen.")
print("Interval selection: PENDING")
print("Early warning selection: PENDING")
print("Final test evaluation: NOT PERFORMED")
print("Files hashed:", len(files_to_hash))
print("Saved to:", SELECTION)