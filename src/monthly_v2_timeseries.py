from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

from statsmodels.tsa.stattools import acf, pacf
from statsmodels.tsa.seasonal import STL
from statsmodels.graphics.tsaplots import plot_acf, plot_pacf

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
    .set_index("month")
)

assert len(train) == 84
assert train.index.max() == pd.Timestamp("2022-12-01")

variables = {
    "Brent": "brent_usd_per_barrel",
    "USD_KZT": "usdkzt_kzt_per_usd",
    "Oil_Price_KZT": "oil_price_kzt_per_barrel"
}

correlation_results = []
seasonality_results = []

for name, column in variables.items():

    y = train[column].astype(float)

    transformations = {
        "Level": y,
        "First_Difference": y.diff().dropna(),
        "Log_Difference": np.log(y).diff().dropna()
    }

    for transformation, series in transformations.items():

        acf_values = acf(
            series,
            nlags=24,
            fft=False
        )

        pacf_values = pacf(
            series,
            nlags=24,
            method="ywm"
        )

        bound = 1.96 / np.sqrt(len(series))

        for lag in range(1, 25):

            correlation_results.append({
                "variable": name,
                "transformation": transformation,
                "lag": lag,
                "ACF": acf_values[lag],
                "PACF": pacf_values[lag],
                "approximate_bound": bound,
                "ACF_above_bound": (
                    abs(acf_values[lag]) > bound
                ),
                "PACF_above_bound": (
                    abs(pacf_values[lag]) > bound
                )
            })

        fig, axes = plt.subplots(
            2, 1, figsize=(10, 7)
        )

        plot_acf(
            series,
            lags=24,
            ax=axes[0],
            zero=False
        )

        plot_pacf(
            series,
            lags=24,
            ax=axes[1],
            method="ywm",
            zero=False
        )

        fig.suptitle(
            f"{name}: {transformation}"
        )

        fig.tight_layout()

        fig.savefig(
            OUTPUT / f"{name}_{transformation}_acf_pacf.png",
            dpi=150
        )

        plt.close(fig)

    stl = STL(
        y,
        period=12,
        robust=True
    ).fit()

    denominator = np.var(
        stl.seasonal + stl.resid
    )

    strength = (
        max(
            0,
            1 - np.var(stl.resid) / denominator
        )
        if denominator > 0
        else np.nan
    )

    seasonality_results.append({
        "variable": name,
        "observations": len(y),
        "seasonal_period": 12,
        "seasonal_strength": strength
    })

    fig = stl.plot()
    fig.set_size_inches(10, 8)
    fig.suptitle(f"{name}: STL Decomposition")
    fig.tight_layout()

    fig.savefig(
        OUTPUT / f"{name}_stl.png",
        dpi=150
    )

    plt.close(fig)

correlations = pd.DataFrame(correlation_results)
seasonality = pd.DataFrame(seasonality_results)

correlations.to_csv(
    OUTPUT / "acf_pacf_results.csv",
    index=False
)

seasonality.to_csv(
    OUTPUT / "seasonality_results.csv",
    index=False
)

target = train["oil_price_kzt_per_barrel"]

returns = target.pct_change() * 100

volatility = pd.DataFrame({
    "monthly_change_pct": returns,
    "rolling_6m_volatility": returns.rolling(6).std(),
    "rolling_12m_volatility": returns.rolling(12).std()
})

volatility.to_csv(
    OUTPUT / "rolling_volatility.csv"
)

fig, ax = plt.subplots(figsize=(11, 5))

volatility[
    [
        "rolling_6m_volatility",
        "rolling_12m_volatility"
    ]
].plot(ax=ax)

ax.set_title("Oil Price KZT: Rolling Volatility")
ax.set_ylabel("Standard deviation (%)")
ax.set_xlabel("Month")

fig.tight_layout()

fig.savefig(
    OUTPUT / "rolling_volatility.png",
    dpi=150
)

plt.close(fig)

print("=== V2 SEASONALITY ===")
print(seasonality.round(4).to_string(index=False))

print("\n=== TARGET ACF AND PACF ===")

target_corr = correlations[
    (correlations["variable"] == "Oil_Price_KZT") &
    (correlations["lag"].isin([1, 2, 3, 6, 12, 24]))
]

print(
    target_corr[
        [
            "transformation",
            "lag",
            "ACF",
            "PACF",
            "ACF_above_bound",
            "PACF_above_bound"
        ]
    ].round(4).to_string(index=False)
)

print("\n=== LOG DIFFERENCE: FIRST 6 LAGS ===")

print(
    correlations[
        (correlations["transformation"] == "Log_Difference") &
        (correlations["lag"] <= 6)
    ][
        ["variable", "lag", "ACF", "PACF"]
    ].round(4).to_string(index=False)
)

print("\n=== MAXIMUM ROLLING VOLATILITY ===")

for column in [
    "rolling_6m_volatility",
    "rolling_12m_volatility"
]:

    print(
        column,
        "Date:", volatility[column].idxmax().date(),
        "Value:", round(volatility[column].max(), 4)
    )

print("\nResults saved successfully.")