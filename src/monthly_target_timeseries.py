from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

from statsmodels.tsa.seasonal import STL
from statsmodels.tsa.stattools import acf, pacf
from statsmodels.graphics.tsaplots import plot_acf, plot_pacf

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
    .asfreq("MS")
)

y = train["oil_price_kzt_per_barrel"]

diff = y.diff().dropna()
log_diff = np.log(y).diff().dropna()

print("\n=== TARGET TIME SERIES ANALYSIS ===")
print("Observations:", len(y))

print("\n=== SEASONALITY ANALYSIS ===")

stl = STL(y, period=12, robust=True).fit()

denominator = np.var(stl.seasonal + stl.resid)

seasonal_strength = (
    max(0, 1 - np.var(stl.resid) / denominator)
    if denominator > 0 else 0
)

print("Seasonal strength:", round(seasonal_strength, 6))
print("Level ACF at lag 12:", round(acf(y, nlags=12)[12], 6))
print("Difference ACF at lag 12:",
      round(acf(diff, nlags=12)[12], 6))
print("Log difference ACF at lag 12:",
      round(acf(log_diff, nlags=12)[12], 6))

fig = stl.plot()
fig.set_size_inches(12, 9)
fig.tight_layout()
fig.savefig(
    OUTPUT / "target_seasonality.png",
    dpi=200
)
plt.close(fig)

print("\n=== ACF AND PACF ===")

results = []

series = {
    "level": y,
    "difference": diff,
    "log_difference": log_diff
}

for name, values in series.items():

    acf_values = acf(values, nlags=12)
    pacf_values = pacf(
        values,
        nlags=12,
        method="ywm"
    )

    print("\nTransformation:", name)

    table = pd.DataFrame({
        "lag": range(13),
        "ACF": acf_values,
        "PACF": pacf_values
    })

    print(table.round(4).to_string(index=False))

    table["transformation"] = name
    results.append(table)

    fig, axes = plt.subplots(
        1, 2, figsize=(13, 5)
    )

    plot_acf(
        values,
        lags=12,
        ax=axes[0],
        zero=False
    )

    plot_pacf(
        values,
        lags=12,
        ax=axes[1],
        method="ywm",
        zero=False
    )

    axes[0].set_title(f"ACF: {name}")
    axes[1].set_title(f"PACF: {name}")

    fig.tight_layout()

    fig.savefig(
        OUTPUT / f"target_{name}_acf_pacf.png",
        dpi=200
    )

    plt.close(fig)

pd.concat(results, ignore_index=True).to_csv(
    OUTPUT / "target_acf_pacf.csv",
    index=False
)

pd.DataFrame([{
    "seasonal_strength": seasonal_strength,
    "level_acf_lag12": acf(y, nlags=12)[12],
    "difference_acf_lag12": acf(diff, nlags=12)[12],
    "log_difference_acf_lag12": acf(log_diff, nlags=12)[12]
}]).to_csv(
    OUTPUT / "target_seasonality.csv",
    index=False
)

print("\n=== TIME SERIES VISUALIZATION ===")

for name, values in series.items():

    plt.figure(figsize=(12, 5))
    plt.plot(values)

    plt.title(f"Oil Price in KZT: {name}")
    plt.xlabel("Month")
    plt.ylabel(
        "KZT per barrel" if name == "level"
        else "Change in KZT" if name == "difference"
        else "Log change"
    )

    if name != "level":
        plt.axhline(0, linestyle="--", alpha=0.5)

    plt.grid(alpha=0.3)
    plt.tight_layout()

    plt.savefig(
        OUTPUT / f"target_{name}.png",
        dpi=200
    )

    plt.close()

print("\nAll time series results saved.")