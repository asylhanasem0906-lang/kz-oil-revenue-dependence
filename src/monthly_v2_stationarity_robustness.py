from pathlib import Path
import pandas as pd
import numpy as np
import warnings

from statsmodels.tsa.stattools import adfuller, kpss
from statsmodels.tools.sm_exceptions import InterpolationWarning

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "outputs/monthly_v2"

OUTPUT.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(
    ROOT / "data/processed/monthly_v2_oil_risk_dataset.csv",
    parse_dates=["month"]
)

train = df[df["split"] == "train"].copy()

assert len(train) == 84

variables = {
    "Brent": "brent_usd_per_barrel",
    "USD_KZT": "usdkzt_kzt_per_usd",
    "Oil_Price_KZT": "oil_price_kzt_per_barrel"
}

results = []

for name, column in variables.items():

    y = train[column].astype(float)

    transformations = {
        "Level": y,
        "First_Difference": y.diff().dropna(),
        "Log_Level": np.log(y),
        "Log_Difference": np.log(y).diff().dropna()
    }

    for transformation, series in transformations.items():

        specifications = ["c", "ct"] if transformation in [
            "Level", "Log_Level"
        ] else ["c"]

        for regression in specifications:

            for lag in [1, 2, 3, 4, 6, 8, 12]:

                adf = adfuller(
                    series,
                    maxlag=lag,
                    regression=regression,
                    autolag=None
                )

                with warnings.catch_warnings(record=True) as caught:

                    warnings.simplefilter(
                        "always",
                        InterpolationWarning
                    )

                    kp = kpss(
                        series,
                        regression=regression,
                        nlags=lag
                    )

                results.append({
                    "variable": name,
                    "transformation": transformation,
                    "regression": regression,
                    "lag": lag,
                    "ADF_statistic": adf[0],
                    "ADF_p_value": adf[1],
                    "KPSS_statistic": kp[0],
                    "KPSS_p_value": kp[1],
                    "ADF_reject_unit_root": adf[1] < 0.05,
                    "KPSS_reject_stationarity": kp[1] < 0.05,
                    "KPSS_warning": "; ".join(
                        str(w.message) for w in caught
                    )
                })

results = pd.DataFrame(results)

results["stationarity_supported"] = (
    results["ADF_reject_unit_root"] &
    ~results["KPSS_reject_stationarity"]
)

results["nonstationarity_supported"] = (
    ~results["ADF_reject_unit_root"] &
    results["KPSS_reject_stationarity"]
)

summary = results.groupby(
    ["variable", "transformation", "regression"]
).agg(
    specifications=("lag", "count"),
    ADF_rejection_pct=("ADF_reject_unit_root", "mean"),
    KPSS_rejection_pct=("KPSS_reject_stationarity", "mean"),
    stationarity_support_pct=("stationarity_supported", "mean"),
    nonstationarity_support_pct=("nonstationarity_supported", "mean")
).reset_index()

pct_columns = [
    "ADF_rejection_pct",
    "KPSS_rejection_pct",
    "stationarity_support_pct",
    "nonstationarity_support_pct"
]

summary[pct_columns] *= 100

results.to_csv(
    OUTPUT / "stationarity_robustness.csv",
    index=False
)

summary.to_csv(
    OUTPUT / "stationarity_robustness_summary.csv",
    index=False
)

print("=== V2 STATIONARITY ROBUSTNESS ===")
print("Total specifications:", len(results))

print("\n=== ROBUSTNESS SUMMARY ===")
print(summary.round(2).to_string(index=False))

print("\nResults saved successfully.")