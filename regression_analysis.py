#!/usr/bin/env python3
"""
Stepwise Backward Elimination Regression (v2.2)
Strategy: start with full features → cut down one-by-one → compare models

Outputs:
  • stepwise_comparison.csv   – one row per step with all metrics
  • stepwise_comparison.png   – R² / Adj-R² / AIC / BIC vs # features
  • best_model_summary.txt    – the chosen "best" model in plain text
  • best_model_scatter.png    – scatter plots for the final predictors
  • coefficients_best.png     – bar chart of the final β values

Run:
  python regression_analysis.py
  python regression_analysis.py --criterion bic
  python regression_analysis.py --criterion adj_r2

Libraries for automated backward elimination (optional):
  • mlxtend.feature_selection.SequentialFeatureSelector
        (forward=False, scoring='adj_r2' | 'aic' | 'bic')
        pip install mlxtend
  • sklearn.feature_selection.RFE                   (with any estimator)
  • sklearn.feature_selection.SequentialFeatureSelector  (sklearn ≥ 1.1)
"""

import argparse
import re
import warnings

warnings.filterwarnings("ignore")

import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import statsmodels.api as sm

plt.rcParams["font.size"] = 11
plt.rcParams["figure.dpi"] = 120

# ══════════════════════════════════════════════════════════════
# LOAD DATA
# ══════════════════════════════════════════════════════════════

INPUT_CSV = "response_synthetic_v2_final.csv"

parser = argparse.ArgumentParser(
    description="Run complete backward-elimination OLS model comparison."
)
parser.add_argument(
    "--criterion",
    choices=("aic", "bic", "adj_r2"),
    default="aic",
    help="Metric used to select the best model (default: aic).",
)
args = parser.parse_args()
selection_criterion = args.criterion

print("📊 Loading synthetic data...")
df = pd.read_csv(INPUT_CSV)
print(f"   Loaded {len(df)} rows × {len(df.columns)} columns")

likert_cols = [c for c in df.columns if "mức độ đồng ý" in c.lower()]
likert_names = [
    "Facilities",
    "Noise_Control",
    "Technology",
    "Space_Organization",
    "Service_Quality",
    "Academic_Resources",
    "Accessibility",
    "Learning_Support",
    "Peer_Influence",
    "Security_Safety",
]


def extract_likert_num(s):
    m = re.search(r"^(\d)", str(s))
    return int(m.group(1)) if m else np.nan


# Build numeric matrix
numeric = pd.DataFrame()
for col, name in zip(likert_cols, likert_names):
    numeric[name] = df[col].apply(extract_likert_num)

dv_col = "Overall_Satisfaction"
numeric["Overall_Satisfaction"] = df[dv_col].apply(extract_likert_num)

print(f"   IVs: {len(likert_names)}  |  DV: {dv_col}")

# ══════════════════════════════════════════════════════════════
# COMPLETE BACKWARD ELIMINATION PATH (p-value driven)
# ══════════════════════════════════════════════════════════════

ALPHA = 0.05
MIN_FEATURES = 1


def fit_ols(feature_names, df_num):
    X = sm.add_constant(df_num[feature_names])
    y = df_num["Overall_Satisfaction"]
    return sm.OLS(y, X).fit()


print("\n" + "=" * 64)
print("🔬  COMPLETE BACKWARD ELIMINATION  (largest p-value removed each step)")
print("=" * 64)

remaining = likert_names.copy()
history = []  # one row per step
models = {}  # step_no -> fitted model

step = 0
while True:
    step += 1
    model = fit_ols(remaining, numeric)
    models[step] = model

    # The least useful predictor defines the next smaller model.
    pvals = model.pvalues.drop("const")
    worst_iv = pvals.idxmax()
    worst_pval = pvals.max()
    dropped = worst_iv if len(remaining) > MIN_FEATURES else "—"

    # record metrics
    history.append(
        {
            "Step": step,
            "n_IVs": len(remaining),
            "Features": ", ".join(remaining),
            "Dropped": dropped,
            "Max_p": worst_pval,
            "R2": model.rsquared,
            "Adj_R2": model.rsquared_adj,
            "AIC": model.aic,
            "BIC": model.bic,
            "F_stat": model.fvalue,
            "F_pvalue": model.f_pvalue,
            "All_signif": bool((pvals < ALPHA).all()),
        }
    )

    print(
        f"   Step {step:>2} | n={len(remaining):>2} | "
        f"R²={model.rsquared:.4f}  Adj-R²={model.rsquared_adj:.4f}  "
        f"AIC={model.aic:7.2f}  BIC={model.bic:7.2f}  "
        f"max p={worst_pval:.4f}  ({worst_iv})"
    )

    # Continue to one predictor so every nested model can be compared.
    if len(remaining) <= MIN_FEATURES:
        print("   Reached one predictor — comparison path complete.\n")
        break

    remaining.remove(worst_iv)

history_df = pd.DataFrame(history)

# ══════════════════════════════════════════════════════════════
# PICK THE BEST MODEL
# ══════════════════════════════════════════════════════════════
# AIC/BIC are minimized; adjusted R² is maximized. AIC is the default
# because it balances fit and complexity, but the criterion is configurable.

print("=" * 64)
print("🏆  SELECTING BEST MODEL")
print("=" * 64)

if selection_criterion == "adj_r2":
    best_idx = int(history_df.loc[history_df["Adj_R2"].idxmax(), "Step"])
else:
    metric = selection_criterion.upper()
    best_idx = int(history_df.loc[history_df[metric].idxmin(), "Step"])

best_steps = {
    "Best_AIC": int(history_df.loc[history_df["AIC"].idxmin(), "Step"]),
    "Best_BIC": int(history_df.loc[history_df["BIC"].idxmin(), "Step"]),
    "Best_Adj_R2": int(history_df.loc[history_df["Adj_R2"].idxmax(), "Step"]),
}
for column, selected_step in best_steps.items():
    history_df[column] = history_df["Step"].eq(selected_step)
history_df["Selected"] = history_df["Step"].eq(best_idx)

best_row = history_df[history_df["Step"] == best_idx].iloc[0]
best_features = [f.strip() for f in best_row["Features"].split(",")]
best_model = models[best_idx]

print(f"   Selected step : {best_idx}")
print(f"   Criterion     : {selection_criterion}")
print(f"   Features      : {best_features}")
print(f"   R²            : {best_row['R2']:.4f}")
print(f"   Adj-R²        : {best_row['Adj_R2']:.4f}")
print(f"   AIC           : {best_row['AIC']:.2f}")
print(f"   BIC           : {best_row['BIC']:.2f}")
print(f"   F-stat        : {best_row['F_stat']:.2f}  (p = {best_row['F_pvalue']:.4g})")

# ══════════════════════════════════════════════════════════════
# SAVE COMPARISON TABLE
# ══════════════════════════════════════════════════════════════

history_df.to_csv("stepwise_comparison.csv", index=False, encoding="utf-8-sig")
print("\n📁 Saved: stepwise_comparison.csv")

# ══════════════════════════════════════════════════════════════
# COMPARISON PLOT  (4 metrics vs n_IVs)
# ══════════════════════════════════════════════════════════════

print("\n📊 Creating comparison plot...")

fig, axes = plt.subplots(2, 2, figsize=(13, 9))

panels = [
    ("R2", "R²", "#2ca02c", "max"),
    ("Adj_R2", "Adjusted R²", "#1f77b4", "max"),
    ("AIC", "AIC", "#d62728", "min"),
    ("BIC", "BIC", "#9467bd", "min"),
]
for ax, (col, label, color, optimum) in zip(axes.flatten(), panels):
    yvals = history_df[col].values
    optimum_idx = (
        history_df[col].idxmax() if optimum == "max" else history_df[col].idxmin()
    )
    optimum_row = history_df.loc[optimum_idx]
    direction = "higher is better" if optimum == "max" else "lower is better"

    ax.plot(
        history_df["n_IVs"],
        yvals,
        color=color,
        marker="o",
        linewidth=2,
        markersize=7,
        label=f"{label} ({direction})",
    )
    ax.scatter(
        [optimum_row["n_IVs"]],
        [optimum_row[col]],
        s=260,
        marker="*",
        color="gold",
        edgecolor="black",
        linewidth=1.2,
        zorder=5,
        label=(
            f"Best: {optimum_row[col]:.4f}, "
            f"{int(optimum_row['n_IVs'])} IVs (Step {int(optimum_row['Step'])})"
        ),
    )
    ax.annotate(
        f"{optimum_row[col]:.4f}",
        (optimum_row["n_IVs"], optimum_row[col]),
        xytext=(8, 10),
        textcoords="offset points",
        fontsize=9,
        fontweight="bold",
        bbox={"boxstyle": "round,pad=0.25", "fc": "white", "ec": color, "alpha": 0.9},
    )
    ax.set_xlabel("Number of IVs")
    ax.set_ylabel(label)
    ax.set_title(f"{label} ({direction})", fontweight="bold")
    ax.grid(True, alpha=0.3)
    ax.legend(loc="best", fontsize=9)
    ax.set_xticks(sorted(history_df["n_IVs"].unique()))

plt.suptitle(
    "Stepwise Backward Elimination — Model Comparison\n(starts with all 10 IVs, drops 1 at a time)",
    fontsize=14,
    fontweight="bold",
    y=1.00,
)
plt.tight_layout()
plt.savefig("stepwise_comparison.png", bbox_inches="tight", dpi=150)
plt.close()
print("   📊 Saved: stepwise_comparison.png")

# ══════════════════════════════════════════════════════════════
# BEST-MODEL COEFFICIENT TABLE  (printed + saved)
# ══════════════════════════════════════════════════════════════

print("\n" + "=" * 64)
print("📋  BEST-MODEL COEFFICIENTS")
print("=" * 64)
print(f"  {'IV':<22} {'β':>8} {'p-value':>10} {'Sig':>6}")
print("  " + "-" * 50)
for name in best_features:
    coef = best_model.params[name]
    pval = best_model.pvalues[name]
    sig = "***" if pval < 0.001 else "**" if pval < 0.01 else "*" if pval < 0.05 else ""
    print(f"  {name:<22} {coef:>8.4f} {pval:>10.4f} {sig:>6}")

# ══════════════════════════════════════════════════════════════
# BEST-MODEL BAR CHART
# ══════════════════════════════════════════════════════════════

print("\n📊 Creating coefficient bar chart for best model...")

fig, ax = plt.subplots(figsize=(10, 5))
coefs = [best_model.params[n] for n in best_features]
pvals = [best_model.pvalues[n] for n in best_features]
colors = [
    "#e74c3c" if p < 0.001 else "#ffa502" if p < 0.01 else "#4d96ff" for p in pvals
]
bars = ax.barh(best_features, coefs, color=colors, edgecolor="white")

for bar, c, p in zip(bars, coefs, pvals):
    sig = "***" if p < 0.001 else "**" if p < 0.01 else "*" if p < 0.05 else ""
    ax.text(
        bar.get_width() + 0.01,
        bar.get_y() + bar.get_height() / 2,
        f"{c:.3f} {sig}",
        va="center",
        fontsize=10,
    )

ax.set_xlabel("Standardized Coefficient (β)", fontsize=12)
ax.set_title(
    f"Best Model (Step {best_idx}, {len(best_features)} IVs)\n"
    f"R²={best_row['R2']:.3f}  Adj-R²={best_row['Adj_R2']:.3f}  "
    f"AIC={best_row['AIC']:.1f}  BIC={best_row['BIC']:.1f}",
    fontsize=13,
    fontweight="bold",
)
ax.axvline(x=0, color="gray", linestyle="--", alpha=0.5)
ax.grid(True, alpha=0.2, axis="x")
plt.tight_layout()
plt.savefig("coefficients_best.png", bbox_inches="tight", dpi=150)
plt.close()
print("   📊 Saved: coefficients_best.png")

# ══════════════════════════════════════════════════════════════
# BEST-MODEL SCATTER PLOTS
# ══════════════════════════════════════════════════════════════

print("\n📊 Creating scatter plots for best-model predictors...")

n_plots = len(best_features)
n_cols = min(3, n_plots)
n_rows = (n_plots + n_cols - 1) // n_cols
fig, axes = plt.subplots(n_rows, n_cols, figsize=(6 * n_cols, 5 * n_rows))
if n_plots == 1:
    axes = np.array([axes])
axes = axes.flatten()

palette = ["#4d96ff", "#6bcb77", "#ffa502", "#9b59b6", "#1abc9c", "#e74c3c"]
np.random.seed(99)

for idx, name in enumerate(best_features):
    ax = axes[idx]
    x = numeric[name].astype(float).values
    y = numeric["Overall_Satisfaction"].astype(float).values
    jx = x + np.random.uniform(-0.3, 0.3, len(x))
    jy = y + np.random.uniform(-0.3, 0.3, len(y))

    ax.scatter(
        jx,
        jy,
        alpha=0.35,
        s=30,
        c=palette[idx % len(palette)],
        edgecolors="white",
        linewidth=0.3,
        zorder=2,
    )

    slope, intercept = np.polyfit(x, y, 1)
    x_line = np.linspace(0.5, 7.5, 100)
    y_line = slope * x_line + intercept
    ax.plot(x_line, y_line, "r-", linewidth=2.5, label=f"β = {slope:.3f}", zorder=3)

    y_pred = slope * x + intercept
    residuals = y - y_pred
    se = np.std(residuals) * np.sqrt(
        1 / len(x) + (x_line - x.mean()) ** 2 / np.sum((x - x.mean()) ** 2)
    )
    ax.fill_between(
        x_line,
        y_line - 1.96 * se,
        y_line + 1.96 * se,
        alpha=0.15,
        color="red",
        label="95% CI",
        zorder=1,
    )

    for level in range(1, 8):
        mask = x == level
        if mask.sum() > 0:
            ax.plot(
                level,
                y[mask].mean(),
                "D",
                color="darkred",
                markersize=8,
                markeredgecolor="white",
                markeredgewidth=1.5,
                zorder=4,
            )

    r = np.corrcoef(x, y)[0, 1]
    pval = best_model.pvalues[name]
    sig = "***" if pval < 0.001 else "**" if pval < 0.01 else "*" if pval < 0.05 else ""
    ax.set_xlabel(name)
    ax.set_ylabel("Overall Satisfaction")
    ax.set_title(
        f"{name} → Overall Satisfaction\nr={r:.3f}  β={slope:.3f}  p={pval:.4f} {sig}",
        fontweight="bold",
        fontsize=10,
    )
    ax.legend(fontsize=8, loc="upper left")
    ax.set_xlim(0.3, 7.7)
    ax.set_ylim(0.3, 7.7)
    ax.set_xticks(range(1, 8))
    ax.set_yticks(range(1, 8))
    ax.grid(True, alpha=0.2)

for idx in range(n_plots, len(axes)):
    axes[idx].set_visible(False)

plt.suptitle(
    f"Best Model — Scatter Plots (Step {best_idx}, {len(best_features)} predictors)",
    fontsize=14,
    fontweight="bold",
    y=1.02,
)
plt.tight_layout(pad=2)
plt.savefig("best_model_scatter.png", bbox_inches="tight", dpi=150)
plt.close()
print("   📊 Saved: best_model_scatter.png")

# ══════════════════════════════════════════════════════════════
# WRITE PLAIN-TEXT SUMMARY
# ══════════════════════════════════════════════════════════════

summary = []
summary.append("STEPWISE BACKWARD ELIMINATION — BEST MODEL")
summary.append("=" * 50)
summary.append(f"Selected step        : {best_idx}")
summary.append(f"Selection criterion  : {selection_criterion}")
summary.append(f"# IVs                : {len(best_features)}")
summary.append(f"Features             : {best_features}")
summary.append(f"R²                   : {best_row['R2']:.4f}")
summary.append(f"Adjusted R²          : {best_row['Adj_R2']:.4f}")
summary.append(f"AIC                  : {best_row['AIC']:.2f}")
summary.append(f"BIC                  : {best_row['BIC']:.2f}")
summary.append(
    f"F-statistic          : {best_row['F_stat']:.2f}  (p = {best_row['F_pvalue']:.4g})"
)
summary.append("")
summary.append("Coefficients")
summary.append("-" * 50)
for name in best_features:
    coef = best_model.params[name]
    pval = best_model.pvalues[name]
    sig = "***" if pval < 0.001 else "**" if pval < 0.01 else "*" if pval < 0.05 else ""
    summary.append(f"  {name:<22} β={coef:>8.4f}  p={pval:>9.4f}  {sig}")
summary.append("")
summary.append("All stepwise results  → stepwise_comparison.csv")
summary.append("Comparison plot       → stepwise_comparison.png")
summary.append("Best-model bar chart  → coefficients_best.png")
summary.append("Best-model scatter    → best_model_scatter.png")
summary.append("")
summary.append("Optional: install mlxtend for automated backward elimination:")
summary.append("  pip install mlxtend")
summary.append("  from mlxtend.feature_selection import SequentialFeatureSelector")
summary.append("  sfs = SequentialFeatureSelector(estimator, k_features=3,")
summary.append("                                    forward=False, scoring='adj_r2')")

with open("best_model_summary.txt", "w", encoding="utf-8") as f:
    f.write("\n".join(summary))

print("\n📁 Saved: best_model_summary.txt")
print("\n" + "=" * 64)
print("✅ REGRESSION ANALYSIS COMPLETE")
print("=" * 64)
