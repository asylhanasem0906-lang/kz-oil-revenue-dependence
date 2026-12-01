from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

OUTPUT = ROOT / "outputs/monthly"

RANKING = OUTPUT / "validation_model_ranking.csv"

SELECTION = OUTPUT / "model_selection.json"

if SELECTION.exists():
    raise FileExistsError(
        "Model selection is already frozen."
    )

ranking = pd.read_csv(RANKING)

assert len(ranking) == 9
assert ranking["eligible"].all()
assert (ranking["observations"] == 12).all()

simplicity_order = {
    "M01_Naive": 1,
    "M02_Seasonal_Naive": 2,
    "M03_SES": 3,
    "M06_ARIMA_010_Drift": 4,
    "M09_Log_Random_Walk_Drift": 5,
    "M05_AR1": 6,
    "M04_Holt": 7,
    "M07_ARIMA_110": 8,
    "M08_ARIMA_011": 9
}

ranking["simplicity"] = (
    ranking["model"].map(simplicity_order)
)

ranking = ranking.sort_values(
    ["MAAL", "MAE", "RMSE", "simplicity"]
).reset_index(drop=True)

benchmarks = ranking[
    ranking["model"].isin([
        "M01_Naive",
        "M02_Seasonal_Naive"
    ])
]

assert len(benchmarks) == 2

best_baseline = benchmarks.iloc[0]

winner = ranking.iloc[0]

if winner["MAAL"] >= best_baseline["MAAL"]:
    winner = best_baseline

def extract_metrics(row):
    return {
        "MAE": float(row["MAE"]),
        "RMSE": float(row["RMSE"]),
        "MAAL": float(row["MAAL"]),
        "bias": float(row["bias"]),
        "observations": int(row["observations"])
    }

improvement = 100 * (
    1 - winner["MAAL"] / best_baseline["MAAL"]
)

tracked_files = [
    ROOT / "PREREGISTRATION.md",
    ROOT / "src/monthly_models.py",
    ROOT / "src/monthly_backtest.py",
    ROOT / "src/monthly_select_model.py",
    RANKING
]

file_hashes = {
    str(path.relative_to(ROOT)).replace("\\", "/"):
    hashlib.sha256(path.read_bytes()).hexdigest()
    for path in tracked_files
}

selection = {
    "selection_status": "frozen",
    "created_at_utc": datetime.now(
        timezone.utc
    ).isoformat(),
    "target": "oil_price_kzt_per_barrel",
    "forecast_horizon_months": 1,
    "training_period": "2021-01 to 2023-12",
    "validation_period": "2024-01 to 2024-12",
    "test_period": "2025-01 to 2025-12",
    "evaluation_type": "pseudo-out-of-sample",
    "selection_metric": "MAAL",
    "overprediction_weight": 2,
    "underprediction_weight": 1,
    "selected_model": str(winner["model"]),
    "selected_model_validation_metrics":
        extract_metrics(winner),
    "best_baseline": str(best_baseline["model"]),
    "baseline_validation_metrics":
        extract_metrics(best_baseline),
    "MAAL_improvement_pct": float(improvement),
    "test_evaluation_performed": False,
    "test_reselection_allowed": False,
    "reestimation_strategy": "expanding_window",
    "file_hashes_sha256": file_hashes
}

with open(SELECTION, "x", encoding="utf-8") as f:
    json.dump(
        selection,
        f,
        indent=4,
        allow_nan=False
    )

print("\n=== MODEL SELECTION ===")

print("Selected model:", winner["model"])
print("Best baseline:", best_baseline["model"])

print(
    "Selected model MAAL:",
    round(winner["MAAL"], 4)
)

print(
    "Baseline MAAL:",
    round(best_baseline["MAAL"], 4)
)

print(
    "MAAL improvement:",
    round(improvement, 4),
    "%"
)

print("Selection status: FROZEN")
print("Test evaluation: NOT PERFORMED")
print("Test reselection: NOT ALLOWED")

print("\nSaved:", SELECTION)