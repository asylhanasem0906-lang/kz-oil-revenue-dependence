from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from statsmodels.tsa.stattools import kpss, zivot_andrews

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
    .copy()
)

y = train["oil_price_kzt_per_barrel"]

log_y = np.log(y)
log_diff = log_y.diff().dropna()
diff = y.diff().dropna()

print("\n=== KPSS ROBUSTNESS ANALYSIS ===")

results = []

series = {
    "Level": y,
    "First Difference": diff,
    "Log Level": log_y,
    "Log Difference": log_diff
}

for name, values in series.items():
    for lag in range(1, 7):

        stat, p, used_lags, _ = kpss(
            values,
            regression="c",
            nlags=lag
        )

        results.append({
            "transformation": name,
            "lags": used_lags,
            "statistic": stat,
            "p_value": p
        })

robustness = pd.DataFrame(results)

print(robustness.round(6).to_string(index=False))

robustness.to_csv(
    OUTPUT / "target_kpss_robustness.csv",
    index=False
)

print("\n=== OUTLIER ANALYSIS ===")

changes = y.pct_change().dropna() * 100

q1 = changes.quantile(0.25)
q3 = changes.quantile(0.75)
iqr = q3 - q1

lower = q1 - 1.5 * iqr
upper = q3 + 1.5 * iqr

outliers = changes[
    (changes < lower) |
    (changes > upper)
]

print("Lower bound:", round(lower, 4))
print("Upper bound:", round(upper, 4))
print("Potential outliers:", len(outliers))

print(outliers.round(4))

outliers.to_csv(
    OUTPUT / "target_outliers.csv",
    header=["monthly_change_pct"]
)

print("\n=== STRUCTURAL BREAK TEST ===")

za = zivot_andrews(
    log_y,
    regression="c",
    maxlag=3,
    autolag="AIC"
)

break_date = log_y.index[za[4]]

print("ZA statistic:", round(za[0], 6))
print("P-value:", round(za[1], 6))
print("Critical values:", za[2])
print("Selected lag:", za[3])
print("Estimated break date:", break_date)

pd.DataFrame([{
    "statistic": za[0],
    "p_value": za[1],
    "critical_value_5pct": za[2]["5%"],
    "selected_lag": za[3],
    "estimated_break_date": break_date
}]).to_csv(
    OUTPUT / "target_structural_break.csv",
    index=False
)

print("\n=== ROLLING VOLATILITY ===")

volatility = changes.rolling(6).std()

print(volatility.dropna().round(4))

volatility.to_csv(
    OUTPUT / "target_rolling_volatility.csv",
    header=["rolling_6m_std_pct"]
)

plt.figure(figsize=(12, 5))

plt.plot(
    volatility,
    label="6-month rolling volatility"
)

plt.title("Oil Price in KZT: Rolling Volatility")
plt.xlabel("Month")
plt.ylabel("Standard deviation (%)")
plt.legend()
plt.grid(alpha=0.3)
plt.tight_layout()

plt.savefig(
    OUTPUT / "target_rolling_volatility.png",
    dpi=200
)

plt.close()

print("\nAll robustness results saved.")