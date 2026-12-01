from pathlib import Path
import pandas as pd
import numpy as np
from statsmodels.tsa.stattools import adfuller, kpss

ROOT = Path(__file__).resolve().parents[1]

df = pd.read_csv(
    ROOT / "data/processed/monthly_oil_risk_dataset.csv"
)

df["month"] = pd.to_datetime(df["month"])
df = df.sort_values("month")

train = df[df["split"] == "train"].copy()

y = train["oil_price_kzt_per_barrel"]

series = {
    "Level": y,
    "First Difference": y.diff().dropna(),
    "Log Level": np.log(y),
    "Log Difference": np.log(y).diff().dropna()
}

results = []

print("\n=== TARGET STATIONARITY ANALYSIS ===")
print("Training period:", train["month"].min(),
      "-", train["month"].max())

for name, values in series.items():

    adf_result = adfuller(
        values,
        regression="c",
        autolag="AIC"
    )

    kpss_result = kpss(
        values,
        regression="c",
        nlags=3
    )

    results.append({
        "transformation": name,
        "observations": len(values),
        "ADF_statistic": adf_result[0],
        "ADF_p_value": adf_result[1],
        "ADF_lags": adf_result[2],
        "KPSS_statistic": kpss_result[0],
        "KPSS_p_value": kpss_result[1],
        "KPSS_lags": kpss_result[2]
    })

results = pd.DataFrame(results)

print("\n=== TEST RESULTS ===")
print(results.round(6).to_string(index=False))

output = ROOT / "outputs/monthly"
output.mkdir(parents=True, exist_ok=True)

results.to_csv(
    output / "target_stationarity.csv",
    index=False
)

print("\n=== INTERPRETATION RULES ===")
print("ADF: p < 0.05 rejects the unit root null.")
print("KPSS: p < 0.05 rejects the stationarity null.")

print("\nResults successfully saved.")