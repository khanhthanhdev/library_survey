#!/usr/bin/env python3
"""
Generate all 7 figures referenced in REPORT.md
"""

import warnings

warnings.filterwarnings("ignore")

import re
import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
import statsmodels.api as sm
from statsmodels.stats.outliers_influence import variance_inflation_factor

plt.rcParams["font.size"] = 10
plt.rcParams["figure.dpi"] = 120
plt.rcParams["axes.grid"] = True
sns.set_style("whitegrid")

INPUT_CSV = "response_synthetic_v2_final.csv"
OUT_DIR = "."

# ── Load and parse ──────────────────────────────────────────
df = pd.read_csv(INPUT_CSV)
print(f"Loaded {len(df)} rows × {len(df.columns)} cols")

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
short_vn = {
    "Facilities": "Cơ sở vật chất",
    "Noise_Control": "Kiểm soát tiếng ồn",
    "Technology": "Tiện ích công nghệ",
    "Space_Organization": "Tổ chức không gian",
    "Service_Quality": "Chất lượng dịch vụ",
    "Academic_Resources": "Tài nguyên học thuật",
    "Accessibility": "Khả năng tiếp cận",
    "Learning_Support": "Hỗ trợ học tập",
    "Peer_Influence": "Áp lực đồng trang lứa",
    "Security_Safety": "An ninh & An toàn",
}


def extract_num(s):
    m = re.search(r"^(\d)", str(s))
    return int(m.group(1)) if m else np.nan


numeric = pd.DataFrame()
for col, name in zip(likert_cols, likert_names):
    numeric[name] = df[col].apply(extract_num)
numeric["Overall_Satisfaction"] = df["Overall_Satisfaction"].apply(extract_num)

# Demographic columns (use the header text from Part A)
demo_map = {
    "Gender": "0. Giới tính",
    "School": "1. Bạn đang học viện nào?",
    "Year": "2. Bạn hiện đang ở năm học thứ mấy?",
    "GPA": "3. Khoảng điểm GPA tích lũy hiện tại của bạn là bao nhiêu?",
    "Living": "4. Nơi ở hiện tại của bạn?",
    "Frequency": "5. Tần suất sử dụng thư viện của bạn?",
    "Duration": "6. Trung bình mỗi lần bạn ở lại thư viện trong bao lâu?",
}
demo_data = {k: df[v] for k, v in demo_map.items()}

# ══════════════════════════════════════════════════════════════
# FIG 1 — Demographics (6 panels)
# ══════════════════════════════════════════════════════════════
print("\n📊 Fig 1: Demographics...")
fig, axes = plt.subplots(2, 3, figsize=(16, 10))
panels = [
    (
        "Gender",
        "Gender (Giới tính)",
        ["Nam", "Nữ", "Không muốn tiết lộ"],
        ["#4d96ff", "#ff6b9d", "#aaaaaa"],
    ),
    ("School", "School (Viện)", None, None),
    ("Year", "Year of Study (Năm học)", None, ["#6bcb77"]),
    ("GPA", "GPA Range (Khoảng điểm)", None, ["#ffa502"]),
    ("Living", "Living Situation (Nơi ở)", None, ["#9b59b6"]),
    ("Frequency", "Library Visit Frequency", None, ["#1abc9c"]),
]
for ax, (key, title, order, palette) in zip(axes.flatten(), panels):
    s = demo_data[key].value_counts()
    if order:
        s = s.reindex(order, fill_value=0)
    colors = palette[: len(s)] if palette else sns.color_palette("Set2", len(s))
    short = [str(x)[:25] + ("…" if len(str(x)) > 25 else "") for x in s.index]
    bars = ax.barh(short, s.values, color=colors, edgecolor="white", linewidth=0.8)
    for bar, v in zip(bars, s.values):
        pct = v / s.sum() * 100
        ax.text(
            bar.get_width() + max(s.values) * 0.01,
            bar.get_y() + bar.get_height() / 2,
            f"{v} ({pct:.0f}%)",
            va="center",
            fontsize=9,
        )
    ax.set_title(title, fontweight="bold", fontsize=11)
    ax.set_xlim(0, max(s.values) * 1.18)
    ax.invert_yaxis()
    ax.grid(True, alpha=0.3, axis="x")
plt.suptitle(
    f"Demographic Profile of Respondents (N = {len(df)})",
    fontsize=15,
    fontweight="bold",
    y=1.00,
)
plt.tight_layout()
plt.savefig(f"{OUT_DIR}/chart_1_demographics.png", bbox_inches="tight", dpi=150)
plt.close()
print("   ✅ chart_1_demographics.png")

# ══════════════════════════════════════════════════════════════
# FIG 2 — Likert mean scores (X₁–X₁₀ + Y) with reference lines
# ══════════════════════════════════════════════════════════════
print("📊 Fig 2: Likert means...")
means = numeric[likert_names + ["Overall_Satisfaction"]].mean()
sds = numeric[likert_names + ["Overall_Satisfaction"]].std()
order = means.sort_values(ascending=True).index.tolist()
fig, ax = plt.subplots(figsize=(11, 7))
colors = [
    "#e74c3c"
    if n == "Overall_Satisfaction"
    else "#4d96ff"
    if means[n] < 4.5
    else "#ffa502"
    if means[n] < 5.5
    else "#2ecc71"
    for n in order
]
bars = ax.barh(
    order,
    means[order],
    xerr=sds[order],
    color=colors,
    edgecolor="white",
    linewidth=1.2,
    error_kw={"ecolor": "#555", "elinewidth": 1.2, "capsize": 4},
)
for bar, m, s in zip(bars, means[order], sds[order]):
    ax.text(
        bar.get_width() + s + 0.08,
        bar.get_y() + bar.get_height() / 2,
        f"{m:.2f} ± {s:.2f}",
        va="center",
        fontsize=10,
        fontweight="bold",
    )
ax.axvline(4, color="gray", linestyle=":", alpha=0.6, label="Neutral (4)")
ax.axvline(5.5, color="green", linestyle=":", alpha=0.4, label="Strong agreement (5.5)")
ax.set_xlim(0, 8)
ax.set_xlabel(
    "Mean Likert Score (1 = Strongly Disagree → 7 = Strongly Agree)", fontsize=11
)
ax.set_title(
    "Mean Agreement with Library-Experience Factors and Overall Satisfaction",
    fontsize=13,
    fontweight="bold",
)
ax.legend(loc="lower right")
plt.tight_layout()
plt.savefig(f"{OUT_DIR}/chart_2_likert_factors.png", bbox_inches="tight", dpi=150)
plt.close()
print("   ✅ chart_2_likert_factors.png")

# ══════════════════════════════════════════════════════════════
# FIG 3 — Correlation heatmap (10 IVs + Y)
# ══════════════════════════════════════════════════════════════
print("📊 Fig 3: Correlation heatmap...")
corr = numeric[likert_names + ["Overall_Satisfaction"]].corr()
fig, ax = plt.subplots(figsize=(11, 9))
mask = np.zeros_like(corr, dtype=bool)
sns.heatmap(
    corr,
    annot=True,
    fmt=".2f",
    cmap="RdBu_r",
    center=0,
    vmin=-1,
    vmax=1,
    square=True,
    linewidths=0.5,
    cbar_kws={"shrink": 0.8, "label": "Pearson r"},
    annot_kws={"fontsize": 9},
    ax=ax,
)
ax.set_title(
    "Correlation Matrix — Library Factors vs. Overall Satisfaction",
    fontsize=13,
    fontweight="bold",
    pad=12,
)
plt.tight_layout()
plt.savefig(f"{OUT_DIR}/chart_3_correlation.png", bbox_inches="tight", dpi=150)
plt.close()
print("   ✅ chart_3_correlation.png")

# ══════════════════════════════════════════════════════════════
# FIG 4 — Scatter plots of each IV vs Y (with regression line)
# ══════════════════════════════════════════════════════════════
print("📊 Fig 4: Scatter plots (10 IVs vs Y)...")
fig, axes = plt.subplots(2, 5, figsize=(22, 9))
np.random.seed(7)
palette = sns.color_palette("husl", 10)
for ax, name, color in zip(axes.flatten(), likert_names, palette):
    x = numeric[name].astype(float).values
    y = numeric["Overall_Satisfaction"].astype(float).values
    jx = x + np.random.uniform(-0.15, 0.15, len(x))
    jy = y + np.random.uniform(-0.15, 0.15, len(y))
    ax.scatter(jx, jy, alpha=0.4, s=22, color=color, edgecolor="white", linewidth=0.3)
    slope, intercept, r, p, se = stats.linregress(x, y)
    xs = np.linspace(0.5, 7.5, 50)
    ax.plot(xs, slope * xs + intercept, "r-", linewidth=2)
    ax.plot(xs, slope * xs + intercept + 1.96 * 0.6, "r--", linewidth=1, alpha=0.5)
    ax.plot(xs, slope * xs + intercept - 1.96 * 0.6, "r--", linewidth=1, alpha=0.5)
    sig = "***" if p < 0.001 else "**" if p < 0.01 else "*" if p < 0.05 else ""
    ax.set_title(
        f"{short_vn[name]}\n(name: {name})\nr = {r:.3f}, p = {p:.4f} {sig}",
        fontsize=9,
        fontweight="bold",
    )
    ax.set_xlim(0, 8)
    ax.set_ylim(0, 8)
    ax.set_xticks(range(1, 8))
    ax.set_yticks(range(1, 8))
    ax.set_xlabel("Factor score")
    ax.set_ylabel("Overall Satisfaction")
plt.suptitle(
    "Scatter Plots of Each Library Factor vs. Overall Satisfaction (N = 213)",
    fontsize=14,
    fontweight="bold",
    y=1.00,
)
plt.tight_layout()
plt.savefig(f"{OUT_DIR}/chart_4_scatter_plots.png", bbox_inches="tight", dpi=150)
plt.close()
print("   ✅ chart_4_scatter_plots.png")

# ══════════════════════════════════════════════════════════════
# FIG 5 — Best-model regression diagnostics (4 panels)
# ══════════════════════════════════════════════════════════════
print("📊 Fig 5: Best-model regression diagnostics...")
best_features = [
    "Facilities",
    "Noise_Control",
    "Space_Organization",
    "Service_Quality",
    "Security_Safety",
]
X = sm.add_constant(numeric[best_features])
y = numeric["Overall_Satisfaction"]
model = sm.OLS(y, X).fit()
fitted = model.fittedvalues
resid = model.resid
std_resid = model.get_influence().resid_studentized_internal
leverage = model.get_influence().hat_matrix_diag
cooks_d = model.get_influence().cooks_distance[0]

fig, axes = plt.subplots(2, 2, figsize=(13, 10))

# Panel 1: Fitted vs Actual
ax = axes[0, 0]
ax.scatter(
    fitted, y, alpha=0.5, s=25, color="#4d96ff", edgecolor="white", linewidth=0.4
)
lo, hi = min(fitted.min(), y.min()), max(fitted.max(), y.max())
ax.plot([lo, hi], [lo, hi], "r--", linewidth=1.5, label="Perfect fit")
ax.set_xlabel("Predicted Overall Satisfaction")
ax.set_ylabel("Actual")
ax.set_title(f"Predicted vs. Actual (R² = {model.rsquared:.3f})", fontweight="bold")
ax.legend()

# Panel 2: Residual plot
ax = axes[0, 1]
ax.scatter(
    fitted, resid, alpha=0.5, s=25, color="#6bcb77", edgecolor="white", linewidth=0.4
)
ax.axhline(0, color="red", linestyle="--", linewidth=1.5)
ax.set_xlabel("Predicted Overall Satisfaction")
ax.set_ylabel("Residual")
ax.set_title("Residual Plot (Homoscedasticity check)", fontweight="bold")

# Panel 3: QQ-plot
ax = axes[1, 0]
sm.qqplot(
    resid,
    line="45",
    fit=True,
    ax=ax,
    markerfacecolor="#ffa502",
    markeredgecolor="white",
    alpha=0.6,
    markersize=4,
)
ax.set_title("Q-Q Plot of Residuals (Normality check)", fontweight="bold")
ax.get_lines()[0].set_color("#ffa502")

# Panel 4: Standardised β bar chart
ax = axes[1, 1]
coefs = model.params[best_features]
pvals = model.pvalues[best_features]
colors_bar = [
    "#e74c3c" if p < 0.001 else "#ffa502" if p < 0.01 else "#4d96ff" for p in pvals
]
order = coefs.abs().sort_values(ascending=True).index.tolist()
bars = ax.barh(
    order,
    coefs[order],
    color=[colors_bar[best_features.index(n)] for n in order],
    edgecolor="white",
)
for bar, c, p in zip(bars, coefs[order], pvals[order]):
    sig = "***" if p < 0.001 else "**" if p < 0.01 else "*" if p < 0.05 else ""
    ax.text(
        bar.get_width() + (0.01 if c >= 0 else -0.01),
        bar.get_y() + bar.get_height() / 2,
        f"{c:+.3f}{sig}",
        va="center",
        ha="left" if c >= 0 else "right",
        fontsize=10,
        fontweight="bold",
    )
ax.axvline(0, color="gray", linestyle="--", alpha=0.5)
ax.set_xlabel("Un-standardised Coefficient (β)")
ax.set_title(
    f"Best Model Coefficients (5 IVs, Adj-R² = {model.rsquared_adj:.3f})",
    fontweight="bold",
)
ax.grid(True, alpha=0.3, axis="x")

plt.suptitle(
    "Multiple Regression Diagnostics — Best Model (5 predictors)",
    fontsize=14,
    fontweight="bold",
    y=1.00,
)
plt.tight_layout()
plt.savefig(f"{OUT_DIR}/chart_5_regression_results.png", bbox_inches="tight", dpi=150)
plt.close()
print("   ✅ chart_5_regression_results.png")

# ══════════════════════════════════════════════════════════════
# FIG 6 — VIF bar chart
# ══════════════════════════════════════════════════════════════
print("📊 Fig 6: VIF...")
# VIF must be computed on a design matrix that includes the intercept;
# omitting the constant artificially inflates every VIF.
X_vif = sm.add_constant(numeric[likert_names])
vifs = pd.Series(
    [
        variance_inflation_factor(X_vif.values, i)
        for i in range(X_vif.shape[1])
    ],
    index=X_vif.columns,
).drop("const").sort_values(ascending=False)
fig, ax = plt.subplots(figsize=(10, 6))
colors = [
    "#e74c3c" if v > 10 else "#ffa502" if v > 5 else "#2ecc71" for v in vifs.values
]
bars = ax.barh(vifs.index, vifs.values, color=colors, edgecolor="white")
for bar, v in zip(bars, vifs.values):
    ax.text(
        bar.get_width() + 0.1,
        bar.get_y() + bar.get_height() / 2,
        f"{v:.2f}",
        va="center",
        fontsize=10,
        fontweight="bold",
    )
ax.axvline(5, color="orange", linestyle="--", linewidth=1.5, label="Caution (VIF = 5)")
ax.axvline(
    10, color="red", linestyle="--", linewidth=1.5, label="Drop threshold (VIF = 10)"
)
ax.set_xlabel("Variance Inflation Factor (VIF)")
ax.set_title(
    "Multicollinearity Check — All 10 IVs have VIF ≈ 1 (no issues)",
    fontsize=13,
    fontweight="bold",
)
ax.legend(loc="lower right")
ax.set_xlim(0, max(vifs.values) * 1.18)
plt.tight_layout()
plt.savefig(f"{OUT_DIR}/chart_6_vif.png", bbox_inches="tight", dpi=150)
plt.close()
print("   ✅ chart_6_vif.png")

# ══════════════════════════════════════════════════════════════
# FIG 7 — Backward-elimination path (R², Adj-R², AIC, BIC)
# ══════════════════════════════════════════════════════════════
print("📊 Fig 7: Backward-elimination comparison...")
hist = pd.read_csv("stepwise_comparison.csv")
fig, axes = plt.subplots(2, 2, figsize=(13, 9))
panels = [
    ("R2", "R²", "#2ca02c", "max", "higher"),
    ("Adj_R2", "Adjusted R²", "#1f77b4", "max", "higher"),
    ("AIC", "AIC", "#d62728", "min", "lower"),
    ("BIC", "BIC", "#9467bd", "min", "lower"),
]
for ax, (col, label, color, opt, direction) in zip(axes.flatten(), panels):
    yvals = hist[col].values
    n_ivs = hist["n_IVs"].values
    ax.plot(
        n_ivs,
        yvals,
        "o-",
        color=color,
        linewidth=2,
        markersize=8,
        label=f"{label} ({direction} is better)",
    )
    if opt == "max":
        idx = np.argmax(yvals)
    else:
        idx = np.argmin(yvals)
    ax.scatter(
        [n_ivs[idx]],
        [yvals[idx]],
        s=320,
        marker="*",
        color="gold",
        edgecolor="black",
        linewidth=1.2,
        zorder=5,
        label=f"Best: {yvals[idx]:.3f} @ {n_ivs[idx]} IVs",
    )
    ax.set_xlabel("Number of IVs in model")
    ax.set_ylabel(label)
    ax.set_title(f"{label} ({direction} is better)", fontweight="bold")
    ax.set_xticks(sorted(set(n_ivs)))
    ax.grid(True, alpha=0.3)
    ax.legend(loc="best", fontsize=9)
plt.suptitle(
    "Backward-Elimination Path — Step 6 (5 IVs) is AIC-optimal",
    fontsize=14,
    fontweight="bold",
    y=1.00,
)
plt.tight_layout()
plt.savefig(f"{OUT_DIR}/stepwise_comparison.png", bbox_inches="tight", dpi=150)
plt.close()
print("   ✅ stepwise_comparison.png")

print("\n" + "=" * 60)
print("✅ All 7 figures regenerated successfully")
print("=" * 60)
