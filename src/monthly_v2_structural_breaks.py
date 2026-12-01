from pathlib import Path
import pandas as pd
import numpy as np

from statsmodels.tsa.stattools import zivot_andrews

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
        "Log_Level": np.log(y)
    }

    for transformation, series in transformations.items():

        for regression in ["c", "t", "ct"]:

            stat, pvalue, critical, lag, break_idx = (
                zivot_andrews(
                    series,
                    trim=0.15,
                    maxlag=6,
                    regression=regression,
                    autolag="AIC"
                )
            )

            break_date = train.loc[
                break_idx, "month"
            ]

            results.append({
                "variable": name,
                "transformation": transformation,
                "regression": regression,
                "observations": len(series),
                "ZA_statistic": stat,
                "p_value": pvalue,
                "critical_1pct": critical["1%"],
                "critical_5pct": critical["5%"],
                "critical_10pct": critical["10%"],
                "selected_lag": lag,
                "candidate_break_date": break_date,
                "reject_unit_root": pvalue < 0.05
            })

results = pd.DataFrame(results)

results.to_csv(
    OUTPUT / "structural_break_results.csv",
    index=False
)

print("=== V2 STRUCTURAL BREAK TESTS ===")
print("Training observations:", len(train))
print("Total specifications:", len(results))

print(
    results[
        [
            "variable",
            "transformation",
            "regression",
            "ZA_statistic",
            "p_value",
            "selected_lag",
            "candidate_break_date",
            "reject_unit_root"
        ]
    ].round(6).to_string(index=False)
)

print("\n=== SUMMARY ===")

print(
    results.groupby("variable").agg(
        specifications=("p_value", "count"),
        unit_root_rejections=("reject_unit_root", "sum")
    ).to_string()
)

print("\nResults saved successfully.")