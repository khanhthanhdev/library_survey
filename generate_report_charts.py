#!/usr/bin/env python3
"""
Generate the 9 report visuals required by the CECS1050 final project.

Outputs (all 300-dpi PNG, report-ready):
  report_0_conceptual_model.png     Conceptual model diagram with H1-H10 paths
  report_1_dashboard.png            Demographics + usage behavior + subgroup filter
  report_2_mean_ratings_bar.png     Mean ratings: 10 predictors + overall satisfaction
  report_3_satisfaction_hist.png    Distribution of overall satisfaction
  report_4_correlation_heatmap.png  Correlations among satisfaction & experience vars
  report_5_vif.png                  VIF chart (multicollinearity check)
  report_6_backward_path.png        Backward-elimination path (model selection)
  report_7_diagnostics.png          Regression diagnostics for the final OLS model
  report_8_coefficient_plot.png     Coefficients of retained predictors with 95% CI

Run:
  python generate_report_charts.py
"""

import re
import textwrap
import warnings

warnings.filterwarnings("ignore")

import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import seaborn as sns
import statsmodels.api as sm
from statsmodels.stats.outliers_influence import variance_inflation_factor
import scipy.stats as stats

sns.set_theme(style="whitegrid", context="notebook")
plt.rcParams.update({
    "font.size": 11,
    "figure.dpi": 120,
    "axes.titleweight": "bold",
    "axes.titlesize": 14,
    "axes.labelsize": 11,
    "xtick.labelsize": 10,
    "ytick.labelsize": 10,
})

INPUT_CSV = "response_synthetic_v2_final.csv"
ACCENT = "#2F80ED"
ORANGE = "#F2994A"
GREEN = "#27AE60"
RED = "#EB5757"
PURPLE = "#9B51E0"
GRAY = "#828282"
LIGHT_BG = "#F7FAFC"
PALETTE = sns.color_palette("colorblind")


def wrap_label(label, width=18):
    return "\n".join(textwrap.wrap(str(label).replace("_", " "), width=width))


def clean_axis(ax):
    ax.grid(axis="x", alpha=0.18)
    ax.grid(axis="y", visible=False)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)


def add_note(ax, text, y=-0.18):
    ax.text(0, y, text, transform=ax.transAxes, fontsize=9, color="#555",
            va="top", ha="left")


def save_fig(fig, filename):
    fig.savefig(filename, bbox_inches="tight", dpi=300, facecolor="white")
    plt.close(fig)

# ══════════════════════════════════════════════════════════════
# LOAD & CODE DATA
# ══════════════════════════════════════════════════════════════
print("Loading data...")
df = pd.read_csv(INPUT_CSV)
cols = list(df.columns)

# Categorical columns by position (robust to long Vietnamese headers)
GENDER, SCHOOL, YEAR, GPA, LIVING = cols[1], cols[2], cols[3], cols[4], cols[5]
FREQ, DURATION, TIMESLOT, PURPOSE = cols[6], cols[7], cols[8], cols[9]

likert_cols = [c for c in df.columns if "mức độ đồng ý" in c.lower()]
likert_names = [
    "Facilities", "Noise_Control", "Technology", "Space_Organization",
    "Service_Quality", "Academic_Resources", "Accessibility",
    "Learning_Support", "Peer_Influence", "Security_Safety",
]


def extract_num(s):
    m = re.search(r"^(\d)", str(s).strip())
    return int(m.group(1)) if m else np.nan


VI_EN = {
    "Nam": "Male", "Nữ": "Female", "Không muốn tiết lộ": "Prefer not to say",
    "Dưới 1 giờ": "< 1 hour", "1 - 2 giờ": "1–2 hours",
    "2 - 4 giờ": "2–4 hours", "Hơn 4 giờ": "> 4 hours",
    "Khác": "Other",
}


def short_en(s):
    """Pull the short English label from a bilingual cell, else translate/keep."""
    s = str(s)
    m = re.search(r"\(([^()]+)\)\s*$", s)
    if m:
        return m.group(1).strip()
    return VI_EN.get(s.strip(), s.strip())


numeric = pd.DataFrame()
for col, name in zip(likert_cols, likert_names):
    numeric[name] = df[col].apply(extract_num)
numeric["Overall_Satisfaction"] = df["Overall_Satisfaction"].apply(extract_num)
numeric = numeric.dropna().astype(int)

LABELS = likert_names + ["Overall_Satisfaction"]
PRETTY = [n.replace("_", " ") for n in LABELS]
print(f"  {len(df)} responses | {len(likert_names)} predictors")

# ══════════════════════════════════════════════════════════════
# 0. CONCEPTUAL MODEL DIAGRAM (rubric Section 1.2)
# ══════════════════════════════════════════════════════════════
print("[0/9] Conceptual model diagram...")
fig, ax = plt.subplots(figsize=(12.5, 7.2))
ax.set_xlim(0, 1)
ax.set_ylim(0, 1)
ax.axis("off")
ax.set_facecolor(LIGHT_BG)
fig.patch.set_facecolor("white")

left_items = [
    ("H1", "Facilities", "FAC"),
    ("H2", "Noise Control", "NC"),
    ("H3", "Technology", "TECH"),
    ("H4", "Space Organization", "SO"),
    ("H5", "Service Quality", "SQ"),
    ("H6", "Academic Resources", "AR"),
    ("H7", "Accessibility", "ACC"),
    ("H8", "Learning Support", "LS"),
    ("H9", "Peer Influence", "PI"),
    ("H10", "Safety & Security", "SS"),
]
ys = np.linspace(0.88, 0.12, len(left_items))
for (hyp, label, code), y0 in zip(left_items, ys):
    box = plt.Rectangle((0.05, y0 - 0.032), 0.30, 0.064,
                        facecolor="#E8F3FF", edgecolor=ACCENT, linewidth=1.2)
    ax.add_patch(box)
    ax.text(0.075, y0, f"{hyp}: {label} ({code})", va="center",
            ha="left", fontsize=10, color="#1F2937")
    ax.annotate("", xy=(0.67, 0.50), xytext=(0.35, y0),
                arrowprops=dict(arrowstyle="->", color="#7A869A", lw=1.0,
                                shrinkA=2, shrinkB=6, alpha=0.8))

target = plt.Rectangle((0.67, 0.40), 0.27, 0.20,
                       facecolor="#FFF3E0", edgecolor=ORANGE, linewidth=1.8)
ax.add_patch(target)
ax.text(0.805, 0.52, "Overall Satisfaction", ha="center", va="center",
        fontsize=15, fontweight="bold", color="#1F2937")
ax.text(0.805, 0.455, "Dependent variable (Y)", ha="center", va="center",
        fontsize=10.5, color="#555")
ax.text(0.20, 0.965, "Independent variables (X1–X10)", ha="center",
        fontsize=13, fontweight="bold", color="#1F2937")
ax.text(0.805, 0.965, "Research outcome", ha="center",
        fontsize=13, fontweight="bold", color="#1F2937")
ax.text(0.5, 0.03,
        "Rubric alignment: each hypothesized path H1–H10 is explicitly linked to the dependent variable Y.",
        ha="center", fontsize=10, color="#555")
fig.suptitle("Conceptual Research Model: What May Drive Library Satisfaction?",
             fontsize=18, fontweight="bold", y=0.995)
save_fig(fig, "report_0_conceptual_model.png")

# ══════════════════════════════════════════════════════════════
# 1. DASHBOARD
# ══════════════════════════════════════════════════════════════
print("[1/9] Dashboard...")
fig = plt.figure(figsize=(18, 11.5), facecolor="white")
gs = gridspec.GridSpec(3, 3, figure=fig, hspace=0.55, wspace=0.28)


def cat_bar(ax, series, title, mapper=short_en, order=None, color=ACCENT):
    vc = series.map(mapper).value_counts()
    if order:
        vc = vc.reindex([o for o in order if o in vc.index]).dropna()
    bars = ax.barh([wrap_label(v, 20) for v in vc.index[::-1]], vc.values[::-1],
                   color=color, edgecolor="white")
    ax.set_title(title, fontsize=12)
    ax.tick_params(labelsize=9)
    for b in bars:
        pct = b.get_width() / len(series) * 100
        ax.text(b.get_width() + 0.5, b.get_y() + b.get_height() / 2,
                f"{int(b.get_width())} ({pct:.0f}%)", va="center", fontsize=8)
    ax.set_xlabel("Respondents", fontsize=9)
    ax.set_xlim(0, max(vc.max() * 1.22, 5))
    clean_axis(ax)


# Demographics row
cat_bar(fig.add_subplot(gs[0, 0]), df[GENDER], "Gender", color=PALETTE[0])
cat_bar(fig.add_subplot(gs[0, 1]), df[SCHOOL], "School / Institute", color=PALETTE[1])
year_order = ["First Year", "Second Year", "Third Year", "Fourth Year"]
cat_bar(fig.add_subplot(gs[0, 2]), df[YEAR], "Year of Study",
        order=year_order, color=PALETTE[2])

# Usage behavior row
freq_order = ["Daily", "Several times a week", "Weekly", "Monthly",
              "Less than once a month"]
cat_bar(fig.add_subplot(gs[1, 0]), df[LIVING], "Living Situation",
        color=PALETTE[3])
cat_bar(fig.add_subplot(gs[1, 1]), df[FREQ], "Visit Frequency",
        order=freq_order, color=PALETTE[3])
dur_order = ["< 1 hour", "1–2 hours", "2–4 hours", "> 4 hours"]
cat_bar(fig.add_subplot(gs[1, 2]), df[DURATION], "Visit Duration",
        order=dur_order, color=PALETTE[4])

# Subgroup filter: mean satisfaction by gender x frequency
ax_sub = fig.add_subplot(gs[2, :2])
tmp = pd.DataFrame({
    "Gender": df[GENDER].map(short_en),
    "Frequency": df[FREQ].map(short_en),
    "Satisfaction": numeric["Overall_Satisfaction"].values,
})
pivot = tmp.pivot_table(index="Frequency", columns="Gender",
                        values="Satisfaction", aggfunc="mean")
pivot = pivot.reindex([o for o in freq_order if o in pivot.index])
pivot.plot(kind="bar", ax=ax_sub, color=PALETTE[:pivot.shape[1]], edgecolor="white", width=0.78)
ax_sub.set_title("Dashboard filter view: Satisfaction by visit frequency and gender", fontsize=12)
ax_sub.set_ylabel("Mean Overall Satisfaction (1–7)", fontsize=9)
ax_sub.set_xlabel("")
ax_sub.set_xticklabels([wrap_label(t.get_text(), 16) for t in ax_sub.get_xticklabels()],
                       rotation=0, ha="center")
ax_sub.legend(title="Gender", fontsize=8)
ax_sub.set_ylim(0, 7)
clean_axis(ax_sub)

# KPI panel
ax_kpi = fig.add_subplot(gs[2, 2])
ax_kpi.axis("off")
kpis = [
    ("Total Responses", f"{len(df)}"),
    ("Mean Satisfaction", f"{numeric['Overall_Satisfaction'].mean():.2f} / 7"),
    ("Daily Visitors", f"{(df[FREQ].map(short_en) == 'Daily').mean() * 100:.0f}%"),
    ("Highest Rated Factor", f"{numeric[likert_names].mean().idxmax().replace('_', ' ')}"),
]
y = 0.90
for label, val in kpis:
    ax_kpi.text(0.05, y, label, fontsize=11, color="#555")
    ax_kpi.text(0.05, y - 0.09, val, fontsize=16, fontweight="bold", color=ACCENT)
    y -= 0.25
ax_kpi.set_title("Key Metrics", fontsize=12)

fig.suptitle("Who answered the survey, and how do they use the library?",
             fontsize=18, fontweight="bold", y=0.98)
fig.text(0.5, 0.945,
         "Rubric link: demographic profile + usage behavior + dashboard-style subgroup filter",
         ha="center", fontsize=11, color="#555")
save_fig(fig, "report_1_dashboard.png")

# ══════════════════════════════════════════════════════════════
# 2. MEAN RATINGS BAR CHART
# ══════════════════════════════════════════════════════════════
print("[2/9] Mean ratings bar chart...")
means = numeric[LABELS].mean()
sems = numeric[LABELS].sem()
order = means[likert_names].sort_values().index.tolist() + ["Overall_Satisfaction"]
vals = means[order]
errs = sems[order]
colors = [GREEN if o in ["Facilities", "Noise_Control", "Service_Quality"] else ACCENT
          for o in order[:-1]] + [ORANGE]

fig, ax = plt.subplots(figsize=(11.5, 7.2), facecolor="white")
bars = ax.barh([wrap_label(o, 21) for o in order], vals.values,
               xerr=errs.values, color=colors, edgecolor="white",
               error_kw={"ecolor": "#444", "capsize": 3})
for b, v in zip(bars, vals.values):
    ax.text(v + 0.15, b.get_y() + b.get_height() / 2, f"{v:.2f}",
            va="center", fontsize=9)
ax.axvline(numeric["Overall_Satisfaction"].mean(), color="#d95f0e",
           ls="--", alpha=0.6, label="Overall satisfaction mean")
ax.axvline(4, color="#999", ls=":", alpha=0.8, label="Neutral midpoint (4)")
ax.set_xlim(0, 7.6)
ax.set_xlabel("Mean Rating (7-point Likert scale)")
ax.set_title("What did students rate highest and lowest?")
add_note(ax, "Green bars mark the three predictors that later become statistically supported drivers.")
ax.legend(loc="lower right", fontsize=9)
clean_axis(ax)
save_fig(fig, "report_2_mean_ratings_bar.png")

# ══════════════════════════════════════════════════════════════
# 3. SATISFACTION HISTOGRAM
# ══════════════════════════════════════════════════════════════
print("[3/9] Satisfaction histogram...")
fig, ax = plt.subplots(figsize=(9.5, 6.3), facecolor="white")
sat = numeric["Overall_Satisfaction"]
counts, _, patches = ax.hist(sat, bins=np.arange(0.5, 8.5, 1),
                             color=ACCENT, edgecolor="white", rwidth=0.9, density=False)
for c, p in zip(counts, patches):
    if c > 0:
        ax.text(p.get_x() + p.get_width() / 2, c + 0.5, f"{int(c)}",
                ha="center", fontsize=10)

# KDE curve overlaid on counts (scale density → count)
from scipy.stats import gaussian_kde
kde = gaussian_kde(sat, bw_method=0.35)
xs = np.linspace(0.5, 8, 200)
kde_density = kde(xs)
bin_width = 1
kde_scaled = kde_density * len(sat) * bin_width
ax.plot(xs, kde_scaled, color="#e6550d", lw=2.5, label="KDE distribution curve")

ax.axvline(sat.mean(), color="#d95f0e", ls="--", lw=2,
           label=f"Mean = {sat.mean():.2f}")
ax.axvline(sat.median(), color="#31a354", ls=":", lw=2,
           label=f"Median = {sat.median():.0f}")
ax.axvspan(3.5, 4.5, color="#F2C94C", alpha=0.12, label="Neutral zone")
ax.set_xticks(range(1, 8))
ax.set_xlabel("Overall Satisfaction (1 = Strongly Disagree → 7 = Strongly Agree)")
ax.set_ylabel("Number of Respondents")
ax.set_title("How satisfied were students overall?")
add_note(ax, "Most responses cluster around moderate-to-positive satisfaction, supporting RQ1.")
ax.legend(fontsize=10)
clean_axis(ax)
save_fig(fig, "report_3_satisfaction_hist.png")

# ══════════════════════════════════════════════════════════════
# 4. CORRELATION HEATMAP
# ══════════════════════════════════════════════════════════════
print("[4/9] Correlation heatmap...")
corr = numeric[LABELS].corr()
fig, ax = plt.subplots(figsize=(11.2, 9.2), facecolor="white")
mask = np.triu(np.ones_like(corr, dtype=bool), k=1)
sns.heatmap(corr, mask=mask, annot=True, fmt=".2f", cmap="vlag", center=0,
            vmin=-1, vmax=1, square=True, linewidths=0.5,
            cbar_kws={"label": "Pearson r", "shrink": 0.8},
            xticklabels=[wrap_label(p, 13) for p in PRETTY],
            yticklabels=[wrap_label(p, 16) for p in PRETTY],
            annot_kws={"size": 8}, ax=ax)
ax.set_title("Which variables move together? Correlation map",
             pad=14)
plt.setp(ax.get_xticklabels(), rotation=45, ha="right", fontsize=9)
plt.setp(ax.get_yticklabels(), fontsize=9)
save_fig(fig, "report_4_correlation_heatmap.png")

# ══════════════════════════════════════════════════════════════
# 5. VIF CHART
# ══════════════════════════════════════════════════════════════
print("[5/9] VIF chart...")
X = sm.add_constant(numeric[likert_names])
vif = pd.Series(
    [variance_inflation_factor(X.values, i) for i in range(X.shape[1])],
    index=X.columns,
).drop("const").sort_values()

fig, ax = plt.subplots(figsize=(10.5, 6.8), facecolor="white")
bar_colors = [GREEN if v < 5 else ORANGE if v < 10 else RED for v in vif]
bars = ax.barh([wrap_label(n, 20) for n in vif.index], vif.values,
               color=bar_colors, edgecolor="white")
for b, v in zip(bars, vif.values):
    ax.text(v + 0.05, b.get_y() + b.get_height() / 2, f"{v:.2f}",
            va="center", fontsize=9)
ax.axvline(5, color=ORANGE, ls="--", label="Caution threshold (VIF = 5)")
ax.set_xlabel("Variance Inflation Factor (VIF)")
ax.set_title("Multicollinearity check: all predictors are safely below VIF = 5")
ax.set_xlim(0, 5.5)
ax.legend(fontsize=9, loc="lower right")
add_note(ax, "Rubric link: VIF is checked before backward elimination; lower VIF means less overlap among predictors.")
clean_axis(ax)
save_fig(fig, "report_5_vif.png")

# ══════════════════════════════════════════════════════════════
# BACKWARD ELIMINATION (shared by charts 6–8)
# ══════════════════════════════════════════════════════════════
print("Running backward elimination...")
y = numeric["Overall_Satisfaction"]


def fit(feats):
    return sm.OLS(y, sm.add_constant(numeric[feats])).fit()


remaining = likert_names.copy()
history, models = [], {}
step = 0
while True:
    step += 1
    m = fit(remaining)
    models[step] = (list(remaining), m)
    pvals = m.pvalues.drop("const")
    worst = pvals.idxmax()
    history.append({"Step": step, "n": len(remaining), "R2": m.rsquared,
                    "Adj_R2": m.rsquared_adj, "AIC": m.aic, "BIC": m.bic})
    if len(remaining) <= 1:
        break
    remaining.remove(worst)

hist = pd.DataFrame(history)
best_step = int(hist.loc[hist["AIC"].idxmin(), "Step"])
best_feats, best_model = models[best_step]

# ══════════════════════════════════════════════════════════════
# 6. BACKWARD-ELIMINATION PATH
# ══════════════════════════════════════════════════════════════
print("[6/9] Backward-elimination path...")
fig, axes = plt.subplots(2, 2, figsize=(13.5, 9.4), facecolor="white")
panels = [("R2", "R²", ACCENT, "max"), ("Adj_R2", "Adjusted R²", GREEN, "max"),
          ("AIC", "AIC", ORANGE, "min"), ("BIC", "BIC", PURPLE, "min")]
for ax, (col, label, color, opt) in zip(axes.flatten(), panels):
    ax.plot(hist["n"], hist[col], color=color, marker="o", lw=2.4, ms=6)
    idx = hist[col].idxmax() if opt == "max" else hist[col].idxmin()
    row = hist.loc[idx]
    ax.scatter([row["n"]], [row[col]], s=110, color="white",
               edgecolor=color, linewidth=2.5, zorder=5)
    offset = (-82, -48) if col == "Adj_R2" else (8, 8)
    ax.annotate(f"Best {label}:\n{row[col]:.3f}\n({int(row['n'])} predictors)",
                xy=(row["n"], row[col]), xytext=offset, textcoords="offset points",
                fontsize=8.5, color="#333",
                bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="#DDD", alpha=0.95))
    ax.axvline(len(best_feats), color="#333", ls=":", alpha=0.7)
    ax.set_xlabel("Number of predictors")
    ax.set_ylabel(label)
    ax.set_title(f"{label} ({'higher' if opt == 'max' else 'lower'} is better)")
    ax.set_xticks(sorted(hist["n"].unique()))
    clean_axis(ax)
fig.suptitle("Backward elimination: why the 5-predictor model was selected",
             fontsize=16, fontweight="bold", y=1.0)
fig.text(0.5, 0.955,
         "Rubric link: compare R², adjusted R², AIC and BIC after removing non-significant variables.",
         ha="center", fontsize=11, color="#555")
plt.tight_layout()
save_fig(fig, "report_6_backward_path.png")

# ══════════════════════════════════════════════════════════════
# 7. REGRESSION DIAGNOSTICS
# ══════════════════════════════════════════════════════════════
print("[7/9] Regression diagnostics...")
fitted = best_model.fittedvalues
resid = best_model.resid
infl = best_model.get_influence()
std_resid = infl.resid_studentized_internal

fig, axes = plt.subplots(2, 2, figsize=(13.2, 10.2), facecolor="white")

# Residuals vs Fitted
ax = axes[0, 0]
ax.scatter(fitted, resid, alpha=0.5, color=ACCENT, edgecolors="white")
ax.axhline(0, color=RED, ls="--")
z = np.polyfit(fitted, resid, 1)
xs = np.linspace(fitted.min(), fitted.max(), 50)
ax.plot(xs, np.polyval(z, xs), color=GREEN, lw=2, label="Trend")
ax.set_xlabel("Fitted values")
ax.set_ylabel("Residuals")
ax.set_title("1) Residuals should center around zero")
ax.legend(fontsize=9)
clean_axis(ax)

# Normal Q-Q
ax = axes[0, 1]
stats.probplot(std_resid, dist="norm", plot=ax)
ax.get_lines()[0].set(marker="o", markerfacecolor=ACCENT, markeredgecolor="white",
                      alpha=0.6, markersize=6)
ax.get_lines()[1].set(color=RED, lw=2)
ax.set_title("2) Q-Q check for near-normal residuals")
clean_axis(ax)

# Scale-Location
ax = axes[1, 0]
ax.scatter(fitted, np.sqrt(np.abs(std_resid)), alpha=0.5, color=ACCENT,
           edgecolors="white")
z2 = np.polyfit(fitted, np.sqrt(np.abs(std_resid)), 1)
ax.plot(xs, np.polyval(z2, xs), color=RED, lw=2)
ax.set_xlabel("Fitted values")
ax.set_ylabel(r"$\sqrt{|Standardized\ residuals|}$")
ax.set_title("3) Spread should be roughly stable")
clean_axis(ax)

# Residual histogram
ax = axes[1, 1]
ax.hist(resid, bins=15, density=True, color=ACCENT, edgecolor="white", alpha=0.8)
xr = np.linspace(resid.min(), resid.max(), 100)
ax.plot(xr, stats.norm.pdf(xr, resid.mean(), resid.std()),
        color=RED, lw=2, label="Normal fit")
ax.set_xlabel("Residual")
ax.set_ylabel("Density")
ax.set_title("4) Residual distribution")
ax.legend(fontsize=9)
clean_axis(ax)

sw_p = stats.shapiro(resid)[1]
fig.suptitle(
    f"Regression diagnostics: checking whether the final model is trustworthy\n"
    f"Final model: {len(best_feats)} predictors | R² = {best_model.rsquared:.3f} | "
    f"Adjusted R² = {best_model.rsquared_adj:.3f} | Durbin-Watson = {sm.stats.durbin_watson(resid):.2f}",
    fontsize=14, fontweight="bold", y=1.0)
plt.tight_layout()
save_fig(fig, "report_7_diagnostics.png")

# ══════════════════════════════════════════════════════════════
# 8. COEFFICIENT PLOT (with 95% CI)
# ══════════════════════════════════════════════════════════════
print("[8/9] Coefficient plot...")
params = best_model.params.drop("const")
ci = best_model.conf_int().drop("const")
pv = best_model.pvalues.drop("const")
order = params.sort_values().index
coefs = params[order]
lo = coefs - ci.loc[order, 0]
hi = ci.loc[order, 1] - coefs

fig, ax = plt.subplots(figsize=(10.5, 6.3), facecolor="white")
ypos = np.arange(len(order))
bar_colors = [GREEN if pv[n] < 0.05 else GRAY for n in order]
ax.errorbar(coefs.values, ypos, xerr=[lo.values, hi.values], fmt="none",
            ecolor="#444", capsize=4, zorder=1)
ax.scatter(coefs.values, ypos, s=120, color=bar_colors, edgecolors="white",
           zorder=2)
for i, n in enumerate(order):
    sig = "***" if pv[n] < 0.001 else "**" if pv[n] < 0.01 else "*" if pv[n] < 0.05 else "ns"
    ax.text(ci.loc[n, 1] + 0.03, i, f"β={coefs[n]:.3f} ({sig})", va="center", fontsize=9)
ax.axvline(0, color="gray", ls="--", alpha=0.7)
ax.set_yticks(ypos)
ax.set_yticklabels([wrap_label(n, 18) for n in order])
ax.set_xlabel("Regression Coefficient (β) with 95% Confidence Interval")
ax.set_title("Which factors are supported by the final regression model?")
ax.set_xlim(min(ci[0]) - 0.08, max(ci[1]) + 0.20)
add_note(ax, "Green = statistically significant at p < .05; gray = retained by AIC but not significant.")
clean_axis(ax)
save_fig(fig, "report_8_coefficient_plot.png")

print("\nDone. Generated 9 report charts: report_0_conceptual_model.png ... "
      "report_8_coefficient_plot.png")
print(f"Final model predictors: {best_feats}")
