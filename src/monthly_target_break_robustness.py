from pathlib import Path
import pandas as pd
import numpy as np
from statsmodels.tsa.stattools import zivot_andrews

ROOT = Path(__file__).resolve().parents[1]

OUTPUT = ROOT / "outputs/monthly"
OUTPUT.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(
    ROOT / "data/processed/monthly_oil_risk_dataset.csv"
)

df["month"] = pd.to_datetime(df["month"])

train = (
    df[df["split"] == "train"]
    .sort_values("month")
    .set_index("month")
)

y = train["oil_price_kzt_per_barrel"]

series = {
    "Level": y,
    "Log Level": np.log(y)
}

specifications = {
    "c": "Intercept break",
    "t": "Trend break",
    "ct": "Intercept and trend break"
}

results = []

print("\n=== STRUCTURAL BREAK ROBUSTNESS ===")
print("Training observations:", len(y))
print("Start:", train.index.min())
print("End:", train.index.max())

for name, values in series.items():

    for regression, description in specifications.items():

        za = zivot_andrews(
            values,
            regression=regression,
            maxlag=3,
            autolag="AIC",
            trim=0.15
        )

        statistic, p_value, critical, lag, break_index = za

        break_date = values.index[break_index]

        results.append({
            "transformation": name,
            "specification": regression,
            "break_type": description,
            "ZA_statistic": statistic,
            "p_value": p_value,
            "critical_5pct": critical["5%"],
            "selected_lag": lag,
            "estimated_break_date": break_date.strftime("%Y-%m"),
            "reject_H0": p_value < 0.05
        })

results = pd.DataFrame(results)

print("\n=== TEST RESULTS ===")
print(results.round(6).to_string(index=False))

print("\n=== SUMMARY ===")
print("Total tests:", len(results))
print("Significant tests:", results["reject_H0"].sum())
print("Non-significant tests:", (~results["reject_H0"]).sum())

results.to_csv(
    OUTPUT / "target_break_robustness.csv",
    index=False
)

print("\nAll structural break results saved.")