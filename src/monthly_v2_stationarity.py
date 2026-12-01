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
assert train["month"].max() == pd.Timestamp("2022-12-01")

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

        adf = adfuller(
            series,
            maxlag=6,
            regression="c",
            autolag="AIC"
        )

        with warnings.catch_warnings(record=True) as caught:

            warnings.simplefilter(
                "always",
                InterpolationWarning
            )

            kp = kpss(
                series,
                regression="c",
                nlags=4
            )

        if adf[1] < 0.05 and kp[1] >= 0.05:
            conclusion = "Stationarity supported"

        elif adf[1] >= 0.05 and kp[1] < 0.05:
            conclusion = "Nonstationarity supported"

        else:
            conclusion = "Inconclusive"

        results.append({
            "variable": name,
            "transformation": transformation,
            "observations": len(series),
            "ADF_statistic": adf[0],
            "ADF_p_value": adf[1],
            "ADF_lags": adf[2],
            "KPSS_statistic": kp[0],
            "KPSS_p_value": kp[1],
            "KPSS_lags": kp[2],
            "KPSS_warning": "; ".join(
                str(w.message) for w in caught
            ),
            "conclusion": conclusion
        })

results = pd.DataFrame(results)

results.to_csv(
    OUTPUT / "stationarity_results.csv",
    index=False
)

print("=== V2 STATIONARITY TESTS ===")
print("Training observations:", len(train))

print(
    results[
        [
            "variable",
            "transformation",
            "ADF_p_value",
            "ADF_lags",
            "KPSS_p_value",
            "conclusion"
        ]
    ].round(6).to_string(index=False)
)

print("\n=== EXTREME MONTHLY CHANGES ===")

column = "oil_price_monthly_change_pct"

extremes = pd.concat([
    train.nsmallest(3, column),
    train.nlargest(3, column)
])

print(
    extremes[
        [
            "month",
            "brent_usd_per_barrel",
            "usdkzt_kzt_per_usd",
            "oil_price_kzt_per_barrel",
            column
        ]
    ].round(2).to_string(index=False)
)

print("\nResults saved successfully.")