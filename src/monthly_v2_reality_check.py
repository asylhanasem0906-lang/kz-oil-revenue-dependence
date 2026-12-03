from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs/monthly_v2"
CHECK = OUT / "reality_check_2026_11"

CHECK.mkdir(parents=True, exist_ok=True)

result_path = CHECK / "reality_check_results.csv"

if result_path.exists():
    raise FileExistsError(
        "Reality Check already exists. Do not overwrite."
    )

forecast_path = OUT / "final_forecasts.csv"

forecasts = pd.read_csv(forecast_path)

assert len(forecasts) == 3

assert set(forecasts["forecast_month"]) == {
    "2026-11-01"
}

brent = 95.66

fx_path = (
    ROOT / "data/raw" /
    "Официальные (рыночные) курсы валют (1).xlsx"
)

fx = pd.read_excel(fx_path)

fx["Date"] = pd.to_datetime(
    fx["Date"], format="%d.%m.%Y"
)

nov = fx.loc[
    (fx["Date"].dt.year == 2026) &
    (fx["Date"].dt.month == 11)
].copy()

assert len(nov) == 30
assert nov["Date"].is_unique
assert nov["USD"].notna().all()
assert (nov["USD"] > 0).all()
assert (nov["USD_quant"] == 1).all()

weekdays = nov.loc[
    nov["Date"].dt.dayofweek < 5
]

assert len(weekdays) == 21

fx_mean = float(weekdays["USD"].mean())

actual = brent * fx_mean

results = forecasts.copy()

results["actual"] = actual
results["brent_actual"] = brent
results["fx_actual"] = fx_mean

results["error"] = (
    results["forecast"] - actual
)

results["absolute_error"] = (
    results["error"].abs()
)

results["squared_error"] = (
    results["error"] ** 2
)

results["asymmetric_loss"] = np.where(
    results["error"] > 0,
    2 * results["absolute_error"],
    results["absolute_error"]
)

results["actual_change_pct"] = (
    actual / results["previous_actual"] - 1
) * 100

results["actual_adverse_event"] = (
    results["actual_change_pct"] <= -5
)

results["actual_severe_event"] = (
    results["actual_change_pct"] <= -10
)

results["interval_covered"] = pd.Series(
    pd.NA,
    index=results.index,
    dtype="boolean"
)

results["interval_score"] = np.nan

mask = (
    results["lower_80"].notna() &
    results["upper_80"].notna()
)

lower = results.loc[mask, "lower_80"]
upper = results.loc[mask, "upper_80"]

results.loc[mask, "interval_covered"] = (
    (actual >= lower) & (actual <= upper)
)

results.loc[mask, "interval_score"] = (
    upper - lower
    + 10 * np.maximum(lower - actual, 0)
    + 10 * np.maximum(actual - upper, 0)
)

results["warning_correct"] = pd.Series(
    pd.NA,
    index=results.index,
    dtype="boolean"
)

warning_mask = results["warning_alert"].notna()

results.loc[warning_mask, "warning_correct"] = (
    results.loc[warning_mask, "warning_alert"]
    .astype(bool)
    ==
    results.loc[warning_mask, "actual_adverse_event"]
)

results["evaluation_type"] = (
    "post_sample_new_observation_check"
)

results["prospective_verified"] = False

results["evaluated_at_utc"] = (
    datetime.now(timezone.utc).isoformat()
)

results = results.sort_values(
    "asymmetric_loss"
)

results.to_csv(
    result_path,
    index=False,
    encoding="utf-8-sig"
)

nov.to_csv(
    CHECK / "november_fx_observations.csv",
    index=False
)

metadata = {
    "forecast_month": "2026-11",
    "brent_actual": brent,
    "brent_source": (
        "https://fred.stlouisfed.org/graph/"
        "fredgraph.csv?id=MCOILBRENTEU"
    ),
    "brent_retrieval_date_reported": "2026-12-04",
    "brent_input_method": (
        "Manually recorded from observed FRED CSV output"
    ),
    "fx_actual": fx_mean,
    "fx_method": "weekday_mean",
    "fx_calendar_observations": len(nov),
    "fx_weekday_observations": len(weekdays),
    "actual_target": actual,
    "forecast_source_sha256": hashlib.sha256(
        forecast_path.read_bytes()
    ).hexdigest(),
    "fx_source_sha256": hashlib.sha256(
        fx_path.read_bytes()
    ).hexdigest(),
    "evaluated_at_utc": datetime.now(
        timezone.utc
    ).isoformat(),
    "prospective_verified": False,
    "first_release_date_verified": False,
    "model_reselection_performed": False,
    "limitations": (
        "The forecast was generated after the target "
        "month ended. Issuance before first publication "
        "has not been independently verified."
    )
}

with open(
    CHECK / "reality_check_metadata.json",
    "w",
    encoding="utf-8"
) as f:
    json.dump(
        metadata,
        f,
        indent=4,
        ensure_ascii=False,
        allow_nan=False
    )

print("=== NOVEMBER 2026 REALITY CHECK ===")

print("Brent:", brent)
print("USD/KZT:", fx_mean)
print("Actual target:", actual)

print("\nForecast evaluation:")

print(
    results[
        [
            "model",
            "forecast",
            "actual",
            "absolute_error",
            "asymmetric_loss",
            "interval_covered",
            "warning_correct"
        ]
    ].to_string(index=False)
)

print("\nActual change (%):")

print(results["actual_change_pct"].iloc[0])

print("\nProspective verified: False")
print("Model reselection: False")

print("\nSaved:", CHECK)