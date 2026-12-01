
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

from statsmodels.graphics.tsaplots import plot_acf, plot_pacf
from statsmodels.tsa.seasonal import STL
from statsmodels.tsa.stattools import acf

ROOT = Path(__file__).resolve().parents[1]

df = pd.read_csv(
    ROOT / "data/processed/monthly_brent_usdkzt_2021_2025.csv"
)

df["month"] = pd.to_datetime(df["month"])
df = df.sort_values("month").set_index("month")

train = df.loc[:"2023-12-31"].asfreq("MS")

output = ROOT / "outputs" / "monthly"
output.mkdir(parents=True, exist_ok=True)

columns = {
    "brent_usd_per_barrel": "Brent",
    "usdkzt_kzt_per_usd": "USD/KZT"
}

print("\n=== 1. TIME SERIES VISUALIZATION ===")

for col, name in columns.items():
    x = train[col]

    for suffix, series in [
        ("level", x),
        ("difference", x.diff().dropna())
    ]:
        plt.figure(figsize=(10, 4))
        plt.plot(series.index, series)
        plt.title(f"{name} - {suffix.title()}")
        plt.xlabel("Month")
        plt.ylabel("Value")
        plt.grid(alpha=0.3)
        plt.tight_layout()
        plt.savefig(
            output / f"{col}_{suffix}.png",
            dpi=200
        )
        plt.close()

print("Time series charts saved.")

print("\n=== 2. SEASONALITY ANALYSIS ===")

for col, name in columns.items():
    x = train[col]

    result = STL(x, period=12, robust=True).fit()

    strength = max(
        0,
        1 - result.resid.var() /
        (result.seasonal + result.resid).var()
    )

    print(f"\n{name}")
    print(f"Seasonal strength: {strength:.4f}")
    print(f"ACF at lag 12: {acf(x, nlags=12)[12]:.4f}")

    fig = result.plot()
    fig.set_size_inches(10, 8)
    fig.tight_layout()
    fig.savefig(
        output / f"{col}_seasonality.png",
        dpi=200
    )
    plt.close(fig)

print("\n=== 3. ACF AND PACF ===")

for col, name in columns.items():
    series = train[col].diff().dropna()

    fig, axes = plt.subplots(2, 1, figsize=(10, 7))

    plot_acf(series, lags=12, ax=axes[0])
    plot_pacf(series, lags=12, ax=axes[1], method="ywm")

    axes[0].set_title(f"{name} - ACF")
    axes[1].set_title(f"{name} - PACF")

    fig.tight_layout()
    fig.savefig(
        output / f"{col}_acf_pacf.png",
        dpi=200
    )
    plt.close(fig)

print("ACF and PACF charts saved.")

print("\n=== 4. CORRELATION ANALYSIS ===")

data = train[list(columns.keys())]

print("\nPearson correlation - Levels")
print(data.corr().round(4))

print("\nPearson correlation - First Differences")
print(data.diff().dropna().corr().round(4))

print("\nSpearman correlation - First Differences")
print(data.diff().dropna().corr(method="spearman").round(4))

print("\n=== ANALYSIS COMPLETED ===")
print("Charts saved to:", output)
