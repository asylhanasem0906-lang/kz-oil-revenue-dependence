
from pathlib import Path
import pandas as pd
import numpy as np
from statsmodels.tsa.stattools import adfuller, kpss, zivot_andrews

ROOT = Path(__file__).resolve().parents[1]

df = pd.read_csv(
    ROOT / "data/processed/monthly_brent_usdkzt_2021_2025.csv"
)

df["month"] = pd.to_datetime(df["month"])
df = df.sort_values("month").set_index("month")

train = df.loc[:"2023-12-31"]

x = train["usdkzt_kzt_per_usd"]

transformations = {
    "Level": x,
    "First Difference": x.diff(),
    "Log Level": np.log(x),
    "Log First Difference": np.log(x).diff()
}

print("\n=== 1. TRANSFORMATION ANALYSIS ===")

for name, series in transformations.items():
    series = series.dropna()

    adf = adfuller(series, regression="c", autolag="AIC")
    kp = kpss(series, regression="c", nlags="auto")

    print(f"\n{name}")
    print(f"Observations: {len(series)}")
    print(f"ADF statistic: {adf[0]:.4f}")
    print(f"ADF p-value: {adf[1]:.6f}")
    print(f"KPSS statistic: {kp[0]:.4f}")
    print(f"KPSS p-value: {kp[1]:.4f}")

print("\n=== 2. KPSS LAG SENSITIVITY ===")

for name in ["First Difference", "Log First Difference"]:
    series = transformations[name].dropna()

    print(f"\n{name}")

    for lag in ["auto", 1, 2, 3, 4, 5, 6]:
        result = kpss(series, regression="c", nlags=lag)

        print(
            f"Lags: {result[2]}, "
            f"Method: {lag}, "
            f"Statistic: {result[0]:.4f}, "
            f"p-value: {result[1]:.4f}"
        )

print("\n=== 3. OUTLIER ANALYSIS ===")

diff = x.diff().dropna()

q1 = diff.quantile(0.25)
q3 = diff.quantile(0.75)
iqr = q3 - q1

lower = q1 - 1.5 * iqr
upper = q3 + 1.5 * iqr

outliers = diff[(diff < lower) | (diff > upper)]

print("Lower bound:", round(lower, 4))
print("Upper bound:", round(upper, 4))
print("Potential outliers:", len(outliers))
print(outliers)

print("\n=== 4. ROLLING STATISTICS ===")

rolling = pd.DataFrame({
    "difference": diff,
    "rolling_mean": diff.rolling(6).mean(),
    "rolling_std": diff.rolling(6).std()
})

print(rolling.dropna().round(4))

print("\n=== 5. STRUCTURAL BREAK TEST ===")

za = zivot_andrews(
    x,
    regression="c",
    autolag="AIC"
)

print(f"ZA statistic: {za[0]:.4f}")
print(f"ZA p-value: {za[1]:.4f}")
print("Estimated break date:", x.index[za[4]].date())
print("Critical values:", za[2])

print("\n=== DIAGNOSTICS COMPLETED ===")
