
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs/monthly_v2"
REALITY = OUT / "reality_check_2026_11"

ARTIFACT = OUT / "artifact.json"

sources = {}


def read_json(path):
    sources[str(path.relative_to(ROOT))] = (
        hashlib.sha256(path.read_bytes()).hexdigest()
    )

    with open(path, encoding="utf-8") as f:
        return json.load(f)


def read_csv(path):
    sources[str(path.relative_to(ROOT))] = (
        hashlib.sha256(path.read_bytes()).hexdigest()
    )

    df = pd.read_csv(path)

    return json.loads(
        df.to_json(
            orient="records",
            double_precision=15
        )
    )


system = read_json(
    OUT / "system_selection.json"
)

dataset = read_csv(
    ROOT / "data/processed/monthly_v2_oil_risk_dataset.csv"
)

artifact = {
    "schema_version": "2.0",
    "project": "Kazakhstan Oil Price Risk Monitor",
    "model_version": "V2",
    "generated_at_utc": datetime.now(
        timezone.utc
    ).isoformat(),

    "target": {
        "name": "Currency-adjusted Brent oil price",
        "variable": "oil_price_kzt_per_barrel",
        "formula": "Brent_USD_per_barrel * USD_KZT",
        "unit": "KZT/barrel",
        "frequency": "monthly",
        "forecast_horizon_months": 1,
        "is_direct_fiscal_revenue_measure": False
    },

    "dataset": {
        "observations": len(dataset),
        "first_month": dataset[0]["month"],
        "last_month": dataset[-1]["month"],
        "training_observations": 84,
        "validation_observations": 36,
        "test_observations": 10,
        "historical_data": dataset
    },

    "methodology": {
        "evaluation_type": "pseudo-out-of-sample",
        "validation_method": "expanding-window rolling-origin",
        "primary_metric": "MAAL",
        "overestimation_cost": 2,
        "underestimation_cost": 1,
        "nominal_interval_coverage": 0.8,
        "adverse_event_threshold_pct": -5,
        "severe_event_threshold_pct": -10,
        "missed_event_cost": 3,
        "false_alarm_cost": 1
    },

    "selected_system": {
        "point_model": system["selected_point_model"],
        "primary_baseline": system["best_point_baseline"],
        "seasonal_baseline": "M02_Seasonal_Naive",
        "interval_method": system["selected_interval_method"],
        "warning_method": system["selected_warning_method"],
        "warning_discrimination_demonstrated": False
    },

    "validation": {
        "model_ranking": read_csv(
            OUT / "validation_model_ranking.csv"
        ),
        "model_metrics": read_csv(
            OUT / "validation_metrics_all_models.csv"
        ),
        "interval_metrics": read_csv(
            OUT / "validation_interval_metrics.csv"
        ),
        "warning_metrics": read_csv(
            OUT / "validation_warning_metrics.csv"
        )
    },

    "test": {
        "evaluation_completed": True,
        "model_reselection_performed": False,
        "point_metrics": read_csv(
            OUT / "test_metrics.csv"
        ),
        "forecasts": read_csv(
            OUT / "test_forecasts.csv"
        ),
        "interval_metrics": read_csv(
            OUT / "test_interval_metrics.csv"
        ),
        "prediction_intervals": read_csv(
            OUT / "test_prediction_intervals.csv"
        ),
        "warning_metrics": read_csv(
            OUT / "test_warning_metrics.csv"
        ),
        "loss_sensitivity": read_csv(
            OUT / "test_loss_sensitivity.csv"
        )
    },

    "diagnostics": {
        "stationarity": read_csv(
            OUT / "stationarity_results.csv"
        ),
        "ar1_coefficients": read_csv(
            OUT / "ar1_coefficients.csv"
        ),
        "ar1_residual_diagnostics": read_csv(
            OUT / "ar1_residual_diagnostics.csv"
        ),
        "forecast_accuracy_significance": read_csv(
            OUT / "forecast_accuracy_significance.csv"
        ),
        "prediction_interval_reliability": read_csv(
            OUT / "prediction_interval_reliability.csv"
        )
    },

    "version_comparison": {
        "common_period_metrics": read_csv(
            OUT / "v1_v2_common_period_metrics.csv"
        ),
        "history_expansion_effect": read_csv(
            OUT / "v1_v2_history_expansion_effect.csv"
        ),
        "exploratory_post_test_analysis": True
    },

    "final_forecast": {
        "target_month": "2026-11",
        "last_observed_month": "2026-10",
        "prospective_verified": False,
        "forecasts": read_csv(
            OUT / "final_forecasts.csv"
        )
    },

    "reality_check": {
        "target_month": "2026-11",
        "evaluation_completed": True,
        "prospective_verified": False,
        "results": read_csv(
            REALITY / "reality_check_results.csv"
        ),
        "metadata": read_json(
            REALITY / "reality_check_metadata.json"
        )
    },

    "limitations": [
        "Historical release dates and vintages are not fully verified.",
        "Historical evaluation is pseudo-out-of-sample.",
        "The target is not a direct fiscal revenue measure.",
        "The test sample contains only ten observations.",
        "Statistical superiority over the naive benchmark is not established.",
        "The selected warning policy does not discriminate between events.",
        "Prediction intervals may fail during extreme market shocks.",
        "The November reality check is not a verified prospective forecast.",
        "The January 2027 prospective experiment is deferred."
    ]
}

artifact["source_files_sha256"] = sources

with open(ARTIFACT, "w", encoding="utf-8") as f:
    json.dump(
        artifact,
        f,
        indent=2,
        ensure_ascii=False,
        allow_nan=False
    )

print("=== V2 ARTIFACT GENERATED ===")
print("Path:", ARTIFACT)
print("Dataset observations:", len(dataset))
print("Selected model:", artifact["selected_system"]["point_model"])
print("Source files:", len(sources))
print("Top-level sections:", len(artifact))
print("File size:", ARTIFACT.stat().st_size, "bytes")
print("Artifact generation completed successfully.")
