from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/processed"
OUTPUT = ROOT / "outputs/monthly_v2"

TARGET = "oil_price_kzt_per_barrel"
BRENT = "brent_usd_per_barrel"
FX = "usdkzt_kzt_per_usd"

v1 = pd.read_csv(
    DATA / "monthly_oil_risk_dataset.csv",
    parse_dates=["month"]
)

v2 = pd.read_csv(
    DATA / "monthly_v2_oil_risk_dataset.csv",
    parse_dates=["month"]
)

assert not v1["month"].duplicated().any()
assert not v2["month"].duplicated().any()

merged = v1[
    ["month", BRENT, FX, TARGET]
].merge(
    v2[["month", BRENT, FX, TARGET]],
    on="month",
    suffixes=("_v1", "_v2"),
    validate="one_to_one"
).sort_values("month")

assert len(merged) == 60

assert merged["month"].tolist() == list(
    pd.date_range(
        "2021-01-01",
        "2025-12-01",
        freq="MS"
    )
)

metrics = []

for variable in [BRENT, FX, TARGET]:

    old = merged[f"{variable}_v1"]
    new = merged[f"{variable}_v2"]

    difference = new - old

    merged[f"{variable}_difference"] = difference

    merged[f"{variable}_difference_pct"] = (
        difference / old * 100
    )

    metrics.append({
        "variable": variable,
        "observations": len(merged),
        "mean_difference": difference.mean(),
        "MAE": difference.abs().mean(),
        "RMSE": np.sqrt(
            (difference ** 2).mean()
        ),
        "max_absolute_difference": (
            difference.abs().max()
        ),
        "mean_absolute_pct_difference": (
            (difference / old).abs().mean() * 100
        ),
        "identical_within_001": int(
            (difference.abs() <= 0.01).sum()
        ),
        "correlation": old.corr(new)
    })

metrics = pd.DataFrame(metrics)

merged.to_csv(
    OUTPUT / "v1_v2_data_overlap.csv",
    index=False
)

metrics.to_csv(
    OUTPUT / "v1_v2_data_audit_metrics.csv",
    index=False
)

print("=== V1 / V2 DATA OVERLAP AUDIT ===")

print("Overlapping months:", len(merged))
print("First month:", merged["month"].min())
print("Last month:", merged["month"].max())

print("\n=== COMPARISON METRICS ===")

print(
    metrics.round(6).to_string(index=False)
)

for variable in [BRENT, FX, TARGET]:

    column = f"{variable}_difference"

    largest = merged.loc[
        merged[column].abs()
        .nlargest(5).index
    ]

    print(f"\n=== LARGEST DIFFERENCES: {variable} ===")

    print(
        largest[
            [
                "month",
                f"{variable}_v1",
                f"{variable}_v2",
                column,
                f"{variable}_difference_pct"
            ]
        ].round(6).to_string(index=False)
    )

print("\nResults saved successfully.")