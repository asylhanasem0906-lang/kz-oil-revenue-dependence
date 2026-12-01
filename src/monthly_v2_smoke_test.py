from pathlib import Path
import pandas as pd
import warnings

from monthly_v2_models import (
    MODEL_NAMES,
    forecast_model
)

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "outputs/monthly_v2"

OUTPUT.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(
    ROOT / "data/processed/monthly_v2_oil_risk_dataset.csv",
    parse_dates=["month"]
)

train = (
    df[df["split"] == "train"]
    .sort_values("month")
    .reset_index(drop=True)
)

assert len(train) == 84
assert train["month"].max() == pd.Timestamp(
    "2022-12-01"
)

results = []

print("=== V2 MODEL SMOKE TEST ===")
print("Training observations:", len(train))
print("Models:", len(MODEL_NAMES))
print("Last training month:", train["month"].max())

for model in MODEL_NAMES:

    prediction = None
    error = ""
    status = "SUCCESS"

    with warnings.catch_warnings(record=True) as caught:

        warnings.simplefilter("always")

        try:

            prediction = forecast_model(
                model,
                train
            )

        except Exception as exc:

            status = "FAILED"
            error = str(exc)

    results.append({
        "model": model,
        "status": status,
        "forecast": prediction,
        "warning_count": len(caught),
        "warnings": "; ".join(
            str(w.message) for w in caught
        ),
        "error": error
    })

results = pd.DataFrame(results)

results.to_csv(
    OUTPUT / "model_smoke_test.csv",
    index=False
)

print(
    results[
        [
            "model",
            "status",
            "forecast",
            "warning_count",
            "error"
        ]
    ].round(4).to_string(index=False)
)

print("\n=== SUMMARY ===")

print(
    results["status"].value_counts().to_string()
)

print(
    "Total warnings:",
    results["warning_count"].sum()
)

print("\nResults saved successfully.")