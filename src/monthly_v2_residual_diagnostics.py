from pathlib import Path
import hashlib
import json

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import statsmodels.api as sm

from statsmodels.tsa.ar_model import AutoReg
from statsmodels.stats.diagnostic import (
    acorr_ljungbox,
    het_arch
)
from statsmodels.stats.stattools import (
    durbin_watson,
    jarque_bera
)
from statsmodels.graphics.tsaplots import plot_acf

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "outputs/monthly_v2"

with open(
    OUTPUT / "system_selection.json",
    encoding="utf-8"
) as file:
    selection = json.load(file)

assert selection["selected_point_model"] == "M05_AR1"

for name, expected in selection[
    "file_hashes_sha256"
].items():

    actual = hashlib.sha256(
        (ROOT / name).read_bytes()
    ).hexdigest()

    if actual != expected:
        raise RuntimeError(
            f"Frozen file changed: {name}"
        )

TARGET = "oil_price_kzt_per_barrel"

df = pd.read_csv(
    ROOT / "data/processed/monthly_v2_oil_risk_dataset.csv",
    parse_dates=["month"]
).sort_values("month").reset_index(drop=True)

assert len(df) == 130

samples = {
    "train": df.iloc[:84],
    "pre_test": df.iloc[:120],
    "full_sample": df
}

coefficients = []
diagnostics = []
residual_records = []

for name, sample in samples.items():

    values = sample[TARGET].to_numpy(
        dtype=float
    )

    model = AutoReg(
        values,
        lags=1,
        trend="c"
    ).fit()

    residuals = np.asarray(model.resid)

    confidence = np.asarray(
        model.conf_int(alpha=0.05)
    )

    for i, parameter in enumerate([
        "intercept",
        "AR1"
    ]):

        coefficients.append({
            "sample": name,
            "observations": len(values),
            "parameter": parameter,
            "coefficient": model.params[i],
            "standard_error": model.bse[i],
            "p_value": model.pvalues[i],
            "CI95_lower": confidence[i, 0],
            "CI95_upper": confidence[i, 1]
        })

    lb = acorr_ljungbox(
        residuals,
        lags=[6, 12],
        model_df=1,
        return_df=True
    )

    jb_stat, jb_p, skew, kurtosis = (
        jarque_bera(residuals)
    )

    arch_stat, arch_p, _, _ = het_arch(
        residuals,
        nlags=6,
        ddof=2
    )

    phi = float(model.params[1])
    intercept = float(model.params[0])

    diagnostics.append({
        "sample": name,
        "observations": len(values),
        "residual_observations": len(residuals),
        "intercept": intercept,
        "AR1_coefficient": phi,
        "implied_long_run_mean": (
            intercept / (1 - phi)
            if abs(phi) < 1
            else np.nan
        ),
        "Durbin_Watson": durbin_watson(
            residuals
        ),
        "Ljung_Box_6_p": lb.loc[
            6, "lb_pvalue"
        ],
        "Ljung_Box_12_p": lb.loc[
            12, "lb_pvalue"
        ],
        "Jarque_Bera_stat": jb_stat,
        "Jarque_Bera_p": jb_p,
        "skewness": skew,
        "kurtosis": kurtosis,
        "ARCH_LM_6_stat": arch_stat,
        "ARCH_LM_6_p": arch_p,
        "residual_mean": residuals.mean(),
        "residual_std": residuals.std(
            ddof=1
        )
    })

    dates = sample["month"].iloc[1:]

    for month, residual in zip(
        dates,
        residuals
    ):

        residual_records.append({
            "sample": name,
            "month": month,
            "residual": residual
        })

    fig, ax = plt.subplots(
        figsize=(11, 4)
    )

    ax.plot(dates, residuals)
    ax.axhline(0, linestyle="--")
    ax.set_title(f"AR1 Residuals — {name}")
    ax.set_ylabel("Residual, KZT/barrel")
    ax.grid(alpha=0.25)

    fig.tight_layout()

    fig.savefig(
        OUTPUT / f"ar1_{name}_residuals.png",
        dpi=180
    )

    plt.close(fig)

    fig, ax = plt.subplots(
        figsize=(9, 4)
    )

    plot_acf(
        residuals,
        lags=24,
        ax=ax,
        zero=False
    )

    ax.set_title(f"Residual ACF — {name}")

    fig.tight_layout()

    fig.savefig(
        OUTPUT / f"ar1_{name}_acf.png",
        dpi=180
    )

    plt.close(fig)

    fig = sm.qqplot(
        residuals,
        line="s"
    )

    plt.title(f"Residual Q-Q Plot — {name}")
    plt.tight_layout()

    fig.savefig(
        OUTPUT / f"ar1_{name}_qq.png",
        dpi=180
    )

    plt.close(fig)

stability = []

for n in range(84, 131):

    sample = df.iloc[:n]

    model = AutoReg(
        sample[TARGET].to_numpy(),
        lags=1,
        trend="c"
    ).fit()

    stability.append({
        "last_observed_month": (
            sample["month"].iloc[-1]
        ),
        "observations": n,
        "intercept": model.params[0],
        "AR1_coefficient": model.params[1],
        "AR1_standard_error": model.bse[1]
    })

stability = pd.DataFrame(stability)

fig, ax = plt.subplots(
    figsize=(11, 5)
)

ax.plot(
    stability["last_observed_month"],
    stability["AR1_coefficient"],
    label="AR1 coefficient"
)

ax.axhline(
    1,
    linestyle="--",
    label="Unit root boundary"
)

ax.axvline(
    pd.Timestamp("2026-01-01"),
    linestyle=":",
    label="Test period begins"
)

ax.set_title("Expanding-window AR1 Stability")
ax.legend()
ax.grid(alpha=0.25)

fig.tight_layout()

fig.savefig(
    OUTPUT / "ar1_coefficient_stability.png",
    dpi=180
)

plt.close(fig)

forecast_errors = []

for split, filename in [
    (
        "validation",
        "validation_forecasts_all_models.csv"
    ),
    (
        "test",
        "test_forecasts.csv"
    )
]:

    forecasts = pd.read_csv(
        OUTPUT / filename,
        parse_dates=["forecast_month"]
    )

    forecasts = forecasts[
        forecasts["model"] == "M05_AR1"
    ].sort_values("forecast_month")

    errors = forecasts["error"].to_numpy()

    lb = acorr_ljungbox(
        errors,
        lags=[3],
        return_df=True
    )

    forecast_errors.append({
        "split": split,
        "observations": len(errors),
        "bias": errors.mean(),
        "error_std": errors.std(ddof=1),
        "MAE": np.abs(errors).mean(),
        "RMSE": np.sqrt(
            np.mean(errors ** 2)
        ),
        "overprediction_pct": (
            (errors > 0).mean() * 100
        ),
        "Ljung_Box_3_p": lb.loc[
            3, "lb_pvalue"
        ]
    })

coefficients = pd.DataFrame(coefficients)
diagnostics = pd.DataFrame(diagnostics)

forecast_errors = pd.DataFrame(
    forecast_errors
)

coefficients.to_csv(
    OUTPUT / "ar1_coefficients.csv",
    index=False
)

diagnostics.to_csv(
    OUTPUT / "ar1_residual_diagnostics.csv",
    index=False
)

pd.DataFrame(residual_records).to_csv(
    OUTPUT / "ar1_residuals.csv",
    index=False
)

stability.to_csv(
    OUTPUT / "ar1_expanding_coefficients.csv",
    index=False
)

forecast_errors.to_csv(
    OUTPUT / "ar1_forecast_error_diagnostics.csv",
    index=False
)

print("=== AR1 COEFFICIENTS ===")

print(
    coefficients.round(6).to_string(
        index=False
    )
)

print("\n=== RESIDUAL DIAGNOSTICS ===")

print(
    diagnostics.round(6).to_string(
        index=False
    )
)

print("\n=== PARAMETER STABILITY ===")

print(
    stability[
        "AR1_coefficient"
    ].describe().round(6).to_string()
)

print("\n=== FORECAST ERROR DIAGNOSTICS ===")

print(
    forecast_errors.round(6).to_string(
        index=False
    )
)

print("\nAll diagnostics are post-selection.")
print("Model reselection: NOT PERFORMED")
print("Results saved successfully.")