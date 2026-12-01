from pathlib import Path
import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from statsmodels.tsa.ar_model import AutoReg
from statsmodels.stats.diagnostic import (
    acorr_ljungbox,
    het_arch
)
from statsmodels.stats.stattools import (
    jarque_bera,
    durbin_watson
)
from statsmodels.graphics.tsaplots import plot_acf
from statsmodels.graphics.gofplots import qqplot

ROOT = Path(__file__).resolve().parents[1]

DATA = ROOT / "data/processed/monthly_oil_risk_dataset.csv"
OUTPUT = ROOT / "outputs/monthly"

TARGET = "oil_price_kzt_per_barrel"

OUTPUT.mkdir(parents=True, exist_ok=True)

with open(
    OUTPUT / "model_selection.json",
    encoding="utf-8"
) as f:
    selection = json.load(f)

assert selection["selected_model"] == "M05_AR1"

df = pd.read_csv(DATA)
df["month"] = pd.to_datetime(df["month"])

df = df.sort_values("month").reset_index(drop=True)

assert len(df) == 60
assert df["month"].is_unique
assert np.isfinite(df[TARGET]).all()
assert (df[TARGET] > 0).all()

assert df["month"].tolist() == pd.date_range(
    "2021-01-01",
    "2025-12-01",
    freq="MS"
).tolist()

assert df["split"].tolist() == (
    ["train"] * 36
    + ["validation"] * 12
    + ["test"] * 12
)

samples = {
    "train": df.iloc[:36],
    "pre_test": df.iloc[:48],
    "full_sample": df
}

coefficients = []
diagnostics = []
residual_records = []

for sample_name, sample in samples.items():

    y = sample[TARGET].to_numpy()

    fitted = AutoReg(
        y,
        lags=1,
        trend="c"
    ).fit()

    residuals = np.asarray(fitted.resid)

    ci = np.asarray(fitted.conf_int(alpha=0.05))

    intercept = float(fitted.params[0])
    phi = float(fitted.params[1])

    stable = abs(phi) < 1

    implied_mean = (
        intercept / (1 - phi)
        if stable
        else np.nan
    )

    for i, name in enumerate(
        ["intercept", "AR1"]
    ):

        coefficients.append({
            "sample": sample_name,
            "observations": len(y),
            "parameter": name,
            "coefficient": fitted.params[i],
            "standard_error": fitted.bse[i],
            "p_value": fitted.pvalues[i],
            "ci_lower_95": ci[i, 0],
            "ci_upper_95": ci[i, 1]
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
        nlags=3,
        ddof=2
    )

    diagnostics.append({
        "sample": sample_name,
        "observations": len(y),
        "residual_observations": len(residuals),
        "intercept": intercept,
        "phi": phi,
        "stable_AR": stable,
        "implied_long_run_mean": implied_mean,
        "residual_mean": residuals.mean(),
        "residual_std": residuals.std(ddof=1),
        "durbin_watson": durbin_watson(residuals),
        "ljung_box_lag6_stat": lb.loc[6, "lb_stat"],
        "ljung_box_lag6_p": lb.loc[6, "lb_pvalue"],
        "ljung_box_lag12_stat": lb.loc[12, "lb_stat"],
        "ljung_box_lag12_p": lb.loc[12, "lb_pvalue"],
        "jarque_bera_stat": jb_stat,
        "jarque_bera_p": jb_p,
        "skewness": skew,
        "kurtosis": kurtosis,
        "arch_lm_stat": arch_stat,
        "arch_lm_p": arch_p,
        "AIC": fitted.aic,
        "BIC": fitted.bic
    })

    for month, residual in zip(
        sample["month"].iloc[1:],
        residuals
    ):

        residual_records.append({
            "sample": sample_name,
            "month": month,
            "residual": residual
        })

    fig, ax = plt.subplots(figsize=(10, 4))

    ax.plot(
        sample["month"].iloc[1:],
        residuals
    )

    ax.axhline(
        0,
        color="black",
        linestyle="--"
    )

    ax.set_title(
        f"AR(1) Residuals - {sample_name}"
    )

    ax.set_ylabel("Residual, KZT/barrel")

    fig.tight_layout()

    fig.savefig(
        OUTPUT / f"ar1_{sample_name}_residuals.png",
        dpi=150
    )

    plt.close(fig)

    fig, ax = plt.subplots(figsize=(9, 4))

    plot_acf(
        residuals,
        lags=12,
        zero=False,
        ax=ax
    )

    ax.set_title(
        f"Residual ACF - {sample_name}"
    )

    fig.tight_layout()

    fig.savefig(
        OUTPUT / f"ar1_{sample_name}_acf.png",
        dpi=150
    )

    plt.close(fig)

    fig, ax = plt.subplots(figsize=(6, 6))

    qqplot(
        residuals,
        line="s",
        ax=ax
    )

    ax.set_title(
        f"Residual Q-Q Plot - {sample_name}"
    )

    fig.tight_layout()

    fig.savefig(
        OUTPUT / f"ar1_{sample_name}_qq.png",
        dpi=150
    )

    plt.close(fig)

coef_df = pd.DataFrame(coefficients)
diag_df = pd.DataFrame(diagnostics)

coef_df.to_csv(
    OUTPUT / "ar1_coefficients.csv",
    index=False
)

diag_df.to_csv(
    OUTPUT / "ar1_residual_diagnostics.csv",
    index=False
)

pd.DataFrame(residual_records).to_csv(
    OUTPUT / "ar1_residuals.csv",
    index=False
)

rolling = []

for end in range(36, 61):

    history = df.iloc[:end]

    fitted = AutoReg(
        history[TARGET].to_numpy(),
        lags=1,
        trend="c"
    ).fit()

    intercept = float(fitted.params[0])
    phi = float(fitted.params[1])

    rolling.append({
        "estimation_end": history["month"].iloc[-1],
        "observations": len(history),
        "intercept": intercept,
        "phi": phi,
        "stable_AR": abs(phi) < 1,
        "implied_long_run_mean": (
            intercept / (1 - phi)
            if abs(phi) < 1
            else np.nan
        )
    })

rolling_df = pd.DataFrame(rolling)

rolling_df.to_csv(
    OUTPUT / "ar1_expanding_coefficients.csv",
    index=False
)

fig, ax = plt.subplots(figsize=(10, 4))

ax.plot(
    rolling_df["estimation_end"],
    rolling_df["phi"],
    marker="o",
    markersize=3
)

ax.axhline(
    1,
    color="red",
    linestyle="--",
    label="Unit root boundary"
)

ax.set_title("AR(1) Expanding-Window Coefficient")
ax.set_ylabel("AR coefficient")
ax.legend()

fig.tight_layout()

fig.savefig(
    OUTPUT / "ar1_coefficient_stability.png",
    dpi=150
)

plt.close(fig)

validation = pd.read_csv(
    OUTPUT / "validation_forecasts_all_models.csv"
)

test = pd.read_csv(
    OUTPUT / "test_forecasts.csv"
)

validation["evaluation"] = "validation"
test["evaluation"] = "test"

errors = pd.concat(
    [validation, test],
    ignore_index=True
)

errors = errors[
    errors["model"] == "M05_AR1"
].copy()

errors["forecast_month"] = pd.to_datetime(
    errors["forecast_month"]
)

errors = errors.sort_values("forecast_month")

assert len(errors) == 24

error_summary = []

for period, group in errors.groupby("evaluation"):

    e = group["error"].to_numpy()

    lb = acorr_ljungbox(
        e,
        lags=[3],
        return_df=True
    )

    error_summary.append({
        "evaluation": period,
        "observations": len(e),
        "mean_forecast_error": e.mean(),
        "error_std": e.std(ddof=1),
        "MAE": np.abs(e).mean(),
        "RMSE": np.sqrt(np.mean(e ** 2)),
        "overprediction_rate_pct":
            100 * np.mean(e > 0),
        "ljung_box_lag3_p":
            lb.loc[3, "lb_pvalue"]
    })

error_summary = pd.DataFrame(error_summary)

error_summary.to_csv(
    OUTPUT / "ar1_forecast_error_diagnostics.csv",
    index=False
)

fig, ax = plt.subplots(figsize=(11, 4))

ax.bar(
    errors["forecast_month"],
    errors["error"],
    width=20
)

ax.axhline(
    0,
    color="black",
    linestyle="--"
)

ax.axvline(
    pd.Timestamp("2025-01-01"),
    color="red",
    linestyle="--",
    label="Test period begins"
)

ax.set_title("AR(1) Out-of-Sample Forecast Errors")
ax.set_ylabel("Forecast minus actual")
ax.legend()

fig.tight_layout()

fig.savefig(
    OUTPUT / "ar1_forecast_errors.png",
    dpi=150
)

plt.close(fig)

print("\n=== AR1 COEFFICIENTS ===")

print(
    coef_df.round(6).to_string(index=False)
)

print("\n=== RESIDUAL DIAGNOSTICS ===")

print(
    diag_df[[
        "sample",
        "observations",
        "phi",
        "stable_AR",
        "implied_long_run_mean",
        "durbin_watson",
        "ljung_box_lag6_p",
        "ljung_box_lag12_p",
        "jarque_bera_p",
        "arch_lm_p"
    ]].round(6).to_string(index=False)
)

print("\n=== EXPANDING COEFFICIENT STABILITY ===")

print(
    rolling_df.round(6).to_string(index=False)
)

print("\n=== FORECAST ERROR DIAGNOSTICS ===")

print(
    error_summary.round(6).to_string(index=False)
)

print("\nSelected model remains: M05_AR1")
print("Model reselection: NOT PERFORMED")
print("All diagnostic results saved.")