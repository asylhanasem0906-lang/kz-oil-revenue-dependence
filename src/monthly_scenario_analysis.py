from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]

DATA = ROOT / "data/processed/monthly_oil_risk_dataset.csv"
OUTPUT = ROOT / "outputs/monthly"

OUTPUT.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(DATA)

df["month"] = pd.to_datetime(df["month"])

df = df.sort_values("month")

last = df.iloc[-1]

base_month = last["month"]

base_brent = float(
    last["brent_usd_per_barrel"]
)

base_fx = float(
    last["usdkzt_kzt_per_usd"]
)

base_value = base_brent * base_fx

assert base_brent > 0
assert base_fx > 0

assert np.isclose(
    base_value,
    last["oil_price_kzt_per_barrel"]
)


def classify(change):

    if change <= -10 + 1e-9:
        return "HIGH"

    if change <= -5 + 1e-9:
        return "MODERATE"

    return "LOW"


def recommendation(risk):

    actions = {
        "LOW": "Continue routine monitoring.",
        "MODERATE": "Review oil-related fiscal assumptions.",
        "HIGH": "Conduct an additional fiscal stress test."
    }

    return actions[risk]


def calculate_scenario(brent_shock, fx_shock):

    new_brent = base_brent * (
        1 + brent_shock / 100
    )

    new_fx = base_fx * (
        1 + fx_shock / 100
    )

    new_value = new_brent * new_fx

    change = 100 * (
        new_value / base_value - 1
    )

    risk = classify(change)

    return {
        "base_month": base_month,
        "base_brent": base_brent,
        "base_usdkzt": base_fx,
        "base_oil_price_kzt": base_value,
        "brent_shock_pct": brent_shock,
        "usdkzt_shock_pct": fx_shock,
        "scenario_brent": new_brent,
        "scenario_usdkzt": new_fx,
        "scenario_oil_price_kzt": new_value,
        "absolute_change_kzt": new_value - base_value,
        "change_pct": change,
        "risk_level": risk,
        "recommendation": recommendation(risk)
    }


SCENARIOS = [
    ("Base Case", 0, 0),
    ("Optimistic", 10, 0),
    ("Oil Price Decline", -10, 0),
    ("Currency Cushioning", -10, 10),
    ("Double Negative Shock", -10, -5),
    ("Severe Stress", -25, 5)
]

records = []

for name, brent_shock, fx_shock in SCENARIOS:

    result = calculate_scenario(
        brent_shock,
        fx_shock
    )

    result["scenario"] = name

    records.append(result)

scenarios = pd.DataFrame(records)

scenarios.to_csv(
    OUTPUT / "scenario_analysis.csv",
    index=False
)

brent_shocks = np.arange(-40, 41, 5)
fx_shocks = np.arange(-20, 21, 5)

grid_records = []

for brent_shock in brent_shocks:

    for fx_shock in fx_shocks:

        result = calculate_scenario(
            brent_shock,
            fx_shock
        )

        grid_records.append(result)

stress_grid = pd.DataFrame(grid_records)

stress_grid.to_csv(
    OUTPUT / "scenario_stress_grid.csv",
    index=False
)

matrix = stress_grid.pivot(
    index="brent_shock_pct",
    columns="usdkzt_shock_pct",
    values="change_pct"
)

matrix = matrix.sort_index(
    ascending=False
)

matrix.to_csv(
    OUTPUT / "scenario_sensitivity_matrix.csv"
)

colors = {
    "LOW": "#329875",
    "MODERATE": "#d7a343",
    "HIGH": "#c65b54"
}

fig, ax = plt.subplots(figsize=(10, 5))

bars = ax.barh(
    scenarios["scenario"],
    scenarios["change_pct"],
    color=scenarios["risk_level"].map(colors)
)

ax.bar_label(
    bars,
    fmt="%.1f%%",
    padding=4
)

ax.axvline(
    0,
    color="black",
    linewidth=0.8
)

ax.axvline(
    -5,
    color="orange",
    linestyle="--",
    label="Moderate threshold"
)

ax.axvline(
    -10,
    color="red",
    linestyle="--",
    label="High threshold"
)

ax.set_xlim(-28, 15)

ax.set_title(
    "Currency-Adjusted Oil Price: Scenario Analysis"
)

ax.set_xlabel(
    "Change relative to base case (%)"
)

ax.invert_yaxis()
ax.legend()
ax.grid(axis="x", alpha=0.2)

fig.tight_layout()

fig.savefig(
    OUTPUT / "scenario_analysis.png",
    dpi=150
)

plt.close(fig)

fig, ax = plt.subplots(figsize=(12, 10))

im = ax.imshow(
    matrix.values,
    cmap="RdYlGn",
    aspect="auto",
    vmin=-50,
    vmax=50
)

ax.set_xticks(
    range(len(matrix.columns)),
    [f"{x:+g}%" for x in matrix.columns]
)

ax.set_yticks(
    range(len(matrix.index)),
    [f"{x:+g}%" for x in matrix.index]
)

ax.set_xlabel("USD/KZT shock")
ax.set_ylabel("Brent price shock")

ax.set_title(
    "Oil Price Stress Testing Sensitivity Matrix"
)

for i in range(len(matrix.index)):

    for j in range(len(matrix.columns)):

        value = matrix.iloc[i, j]

        ax.text(
            j,
            i,
            f"{value:.1f}%",
            ha="center",
            va="center",
            fontsize=8
        )

fig.colorbar(
    im,
    ax=ax,
    label="Change in oil price in KZT (%)"
)

fig.tight_layout()

fig.savefig(
    OUTPUT / "scenario_sensitivity_heatmap.png",
    dpi=150
)

plt.close(fig)

print("\n=== SCENARIO ANALYSIS ===")

print("Base month:", base_month.date())
print("Base Brent:", round(base_brent, 4))
print("Base USD/KZT:", round(base_fx, 4))
print("Base oil price in KZT:", round(base_value, 4))

print("\n=== SCENARIO RESULTS ===")

print(
    scenarios[[
        "scenario",
        "brent_shock_pct",
        "usdkzt_shock_pct",
        "scenario_oil_price_kzt",
        "change_pct",
        "risk_level"
    ]].round(4).to_string(index=False)
)

print("\n=== STRESS TEST SUMMARY ===")

print("Total combinations:", len(stress_grid))

print(
    stress_grid["risk_level"].value_counts()
)

print(
    "Worst scenario change:",
    round(stress_grid["change_pct"].min(), 4),
    "%"
)

print(
    "Best scenario change:",
    round(stress_grid["change_pct"].max(), 4),
    "%"
)

print("\n=== SENSITIVITY MATRIX ===")

print(matrix.round(2).to_string())

print(
    "\nNOTE: Scenarios are conditional stress tests,"
    " not statistical forecasts."
)

print(
    "No scenario probabilities are assigned."
)

print(
    "The target is an oil-price proxy,"
    " not actual fiscal revenue."
)

print("\nAll scenario results saved.")