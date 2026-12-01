
from pathlib import Path
import pandas as pd
from statsmodels.tsa.stattools import adfuller, kpss

ROOT = Path(__file__).resolve().parents[1]

df = pd.read_csv(
    ROOT / "data/processed/monthly_brent_usdkzt_2021_2025.csv"
)

df["month"] = pd.to_datetime(df["month"])
df = df.sort_values("month")

train = df[df["month"] < "2024-01-01"]

columns = [
    "brent_usd_per_barrel",
    "usdkzt_kzt_per_usd"
]

def run_tests(series, name):
    series = series.dropna()

    adf = adfuller(series, regression="c", autolag="AIC")
    kp = kpss(series, regression="c", nlags="auto")

    print(f"\n=== {name} ===")
    print("Observations:", len(series))
    print(f"ADF statistic: {adf[0]:.4f}")
    print(f"ADF p-value: {adf[1]:.4f}")
    print(f"KPSS statistic: {kp[0]:.4f}")
    print(f"KPSS p-value: {kp[1]:.4f}")

for col in columns:
    run_tests(train[col], col + " - Level")
    run_tests(train[col].diff(), col + " - First Difference")
