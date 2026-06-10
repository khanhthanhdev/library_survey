#!/usr/bin/env python3
"""
Generate 12+ insight-driven charts for the VinUni Library survey.
Each chart answers a specific research question.
"""

import warnings
warnings.filterwarnings("ignore")

import re
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import seaborn as sns
from scipy import stats
from math import pi

plt.rcParams["font.size"] = 10
plt.rcParams["figure.dpi"] = 150
plt.rcParams["axes.grid"] = True
sns.set_style("whitegrid")
sns.set_context("notebook", font_scale=1.1)

INPUT_CSV = "response_synthetic_v2_final.csv"

# ── Load and parse ──────────────────────────────────────────
df = pd.read_csv(INPUT_CSV)
print(f"Loaded {len(df)} rows × {len(df.columns)} cols")

likert_cols = [c for c in df.columns if "mức độ đồng ý" in c.lower()]
likert_names = [
    "Facilities", "Noise_Control", "Technology", "Space_Organization",
    "Service_Quality", "Academic_Resources", "Accessibility",
    "Learning_Support", "Peer_Influence", "Security_Safety",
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
    "Peer_Influence": "Áp lực bạn bè",
    "Security_Safety": "An ninh & An toàn",
}
short_en = {
    "Facilities": "Facilities",
    "Noise_Control": "Noise Ctrl",
    "Technology": "Technology",
    "Space_Organization": "Space Org",
    "Service_Quality": "Service Q",
    "Academic_Resources": "Acad. Res",
    "Accessibility": "Accessibility",
    "Learning_Support": "Learning Sup",
    "Peer_Influence": "Peer Influ",
    "Security_Safety": "Security",
}

def extract_num(s):
    m = re.search(r"^(\d)", str(s))
    return int(m.group(1)) if m else np.nan

numeric = pd.DataFrame()
for col, name in zip(likert_cols, likert_names):
    numeric[name] = df[col].apply(extract_num)
numeric["Overall_Satisfaction"] = df["Overall_Satisfaction"].apply(extract_num)

# Demographics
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

# Regression coefficients (from best model)
betas = {
    "Facilities": 0.268, "Noise_Control": 0.271,
    "Space_Organization": -0.097, "Service_Quality": 0.270,
    "Security_Safety": -0.079,
}

# ══════════════════════════════════════════════════════════════
# CHART 8 — Radar Chart: Factor Profile by Gender
# Q: Do male and female students perceive library factors differently?
# ══════════════════════════════════════════════════════════════
print("\n📊 Chart 8: Radar chart by gender...")
fig, ax = plt.subplots(figsize=(10, 10), subplot_kw=dict(polar=True))
categories = [short_en[n] for n in likert_names]
N = len(categories)
angles = [n / float(N) * 2 * pi for n in range(N)]
angles += angles[:1]

gender_order = ["Nam", "Nữ", "Không muốn tiết lộ"]
gender_colors = ["#4d96ff", "#ff6b9d", "#aaaaaa"]
gender_labels = ["Male", "Female", "Prefer not to say"]

for g, color, label in zip(gender_order, gender_colors, gender_labels):
    mask = demo_data["Gender"] == g
    if mask.sum() == 0:
        continue
    values = numeric.loc[mask, likert_names].mean().values.tolist()
    values += values[:1]
    ax.plot(angles, values, "o-", linewidth=2.5, color=color, label=f"{label} (n={mask.sum()})")
    ax.fill(angles, values, alpha=0.1, color=color)

ax.set_xticks(angles[:-1])
ax.set_xticklabels(categories, fontsize=9, fontweight="bold")
ax.set_ylim(0, 7)
ax.set_yticks([1, 2, 3, 4, 5, 6, 7])
ax.set_yticklabels(["1", "2", "3", "4", "5", "6", "7"], fontsize=8)
ax.set_title("Library Factor Perception by Gender\nDo males and females rate the library differently?",
             fontsize=13, fontweight="bold", pad=30)
ax.legend(loc="upper right", bbox_to_anchor=(1.35, 1.1), fontsize=10)
plt.tight_layout()
plt.savefig("chart_8_radar_gender.png", bbox_inches="tight", dpi=150)
plt.close()
print("   ✅ chart_8_radar_gender.png")

# ══════════════════════════════════════════════════════════════
# CHART 9 — Importance vs Performance Gap Analysis
# Q: Which factors matter most but are rated lowest?
# ══════════════════════════════════════════════════════════════
print("📊 Chart 9: Importance-Performance gap analysis...")
# Use correlation with satisfaction as "importance"
importance = {}
for name in likert_names:
    r, _ = stats.pearsonr(numeric[name], numeric["Overall_Satisfaction"])
    importance[name] = r

performance = numeric[likert_names].mean()

gap_data = pd.DataFrame({
    "Factor": [short_en[n] for n in likert_names],
    "Importance (r)": [importance[n] for n in likert_names],
    "Performance (Mean)": [performance[n] for n in likert_names],
    "Beta (if in model)": [betas.get(n, 0) for n in likert_names],
    "In_Model": [n in betas for n in likert_names],
})

fig, ax = plt.subplots(figsize=(12, 8))
for _, row in gap_data.iterrows():
    color = "#e74c3c" if row["In_Model"] and row["Beta (if in model)"] > 0 else \
            "#ffa502" if row["In_Model"] else "#95a5a6"
    marker = "★" if row["In_Model"] else "●"
    ax.scatter(row["Performance (Mean)"], row["Importance (r)"],
               s=200, c=color, edgecolors="black", linewidth=1.2, zorder=5)
    ax.annotate(row["Factor"], (row["Performance (Mean)"], row["Importance (r)"]),
                textcoords="offset points", xytext=(10, 5), fontsize=9, fontweight="bold")

# Quadrant lines
ax.axhline(y=0.35, color="gray", linestyle="--", alpha=0.5)
ax.axvline(x=4.5, color="gray", linestyle="--", alpha=0.5)
ax.text(5.8, 0.48, "KEEP UP\n(High importance,\nHigh performance)", fontsize=8, ha="center",
        color="green", fontweight="bold", alpha=0.7)
ax.text(3.5, 0.48, "CONCENTRATE HERE\n(High importance,\nLow performance)", fontsize=8,
        ha="center", color="red", fontweight="bold", alpha=0.7)
ax.text(5.8, 0.25, "LOW PRIORITY\n(Low importance,\nHigh performance)", fontsize=8,
        ha="center", color="gray", fontweight="bold", alpha=0.7)
ax.text(3.5, 0.25, "POSSIBLE OVERKILL\n(Low importance,\nLow performance)", fontsize=8,
        ha="center", color="gray", fontweight="bold", alpha=0.7)

ax.set_xlabel("Performance Score (Mean Likert Rating)", fontsize=11)
ax.set_ylabel("Importance (Pearson r with Overall Satisfaction)", fontsize=11)
ax.set_title("Importance–Performance Gap Analysis\nWhich factors matter most but are rated lowest?",
             fontsize=13, fontweight="bold")
ax.set_xlim(3.2, 6.2)
ax.set_ylim(0.2, 0.52)
plt.tight_layout()
plt.savefig("chart_9_gap_analysis.png", bbox_inches="tight", dpi=150)
plt.close()
print("   ✅ chart_9_gap_analysis.png")

# ══════════════════════════════════════════════════════════════
# CHART 10 — Stacked Bar: Likert Distribution for Each Factor
# Q: What is the full distribution of responses, not just the mean?
# ══════════════════════════════════════════════════════════════
print("📊 Chart 10: Stacked bar (Likert distribution)...")
likert_labels = ["1-Strongly\nDisagree", "2-Disagree", "3-Somewhat\nDisagree",
                 "4-Neutral", "5-Somewhat\nAgree", "6-Agree", "7-Strongly\nAgree"]
colors_stack = ["#c0392b", "#e74c3c", "#f39c12", "#f1c40f",
                "#2ecc71", "#27ae60", "#1e8449"]

fig, ax = plt.subplots(figsize=(16, 8))
bottom = np.zeros(len(likert_names))
for i in range(7):
    counts = [(numeric[n] == i + 1).sum() for n in likert_names]
    pcts = [c / len(numeric) * 100 for c in counts]
    bars = ax.barh(likert_names, pcts, left=bottom, color=colors_stack[i],
                   edgecolor="white", linewidth=0.5, label=likert_labels[i])
    # Add percentage labels for segments > 8%
    for j, (pct, b) in enumerate(zip(pcts, bottom)):
        if pct > 8:
            ax.text(b + pct / 2, j, f"{pct:.0f}%", ha="center", va="center",
                    fontsize=8, fontweight="bold", color="white")
    bottom += pcts

ax.set_xlabel("Percentage of Responses (%)", fontsize=11)
ax.set_title("Full Likert Distribution by Factor\n(Not just the mean — see the spread)",
             fontsize=13, fontweight="bold")
ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.08), ncol=7, fontsize=9)
ax.set_xlim(0, 100)
ax.invert_yaxis()
plt.tight_layout()
plt.savefig("chart_10_stacked_likert.png", bbox_inches="tight", dpi=150)
plt.close()
print("   ✅ chart_10_stacked_likert.png")

# ══════════════════════════════════════════════════════════════
# CHART 11 — Violin Plot: Satisfaction Distribution by School
# Q: Do students from different schools rate satisfaction differently?
# ══════════════════════════════════════════════════════════════
print("📊 Chart 11: Violin plot by school...")
fig, ax = plt.subplots(figsize=(12, 7))
school_order = demo_data["School"].value_counts().index.tolist()
vp = sns.violinplot(x=demo_data["School"], y=numeric["Overall_Satisfaction"],
                     order=school_order, palette="Set2", inner="quartile",
                     ax=ax, cut=0, linewidth=1)
sns.stripplot(x=demo_data["School"], y=numeric["Overall_Satisfaction"],
              order=school_order, color="black", alpha=0.3, size=3, ax=ax)

# Add means
for i, school in enumerate(school_order):
    mask = demo_data["School"] == school
    mean_val = numeric.loc[mask, "Overall_Satisfaction"].mean()
    ax.plot(i, mean_val, "D", color="red", markersize=10, zorder=5)
    ax.text(i, mean_val + 0.2, f"μ={mean_val:.2f}", ha="center", fontsize=9,
            fontweight="bold", color="red")

ax.set_xticklabels([str(s)[:20] for s in school_order], rotation=15, ha="right")
ax.set_ylabel("Overall Satisfaction (1–7 Likert)")
ax.set_xlabel("College / Institute")
ax.set_title("Satisfaction Distribution by School\n(White dot = median, Red diamond = mean)",
             fontsize=13, fontweight="bold")
plt.tight_layout()
plt.savefig("chart_11_violin_school.png", bbox_inches="tight", dpi=150)
plt.close()
print("   ✅ chart_11_violin_school.png")

# ══════════════════════════════════════════════════════════════
# CHART 12 — Heatmap: Mean Satisfaction by Year × Frequency
# Q: Does visit frequency interact with study year to affect satisfaction?
# ══════════════════════════════════════════════════════════════
print("📊 Chart 12: Heatmap year × frequency...")
year_freq = pd.DataFrame({
    "Year": demo_data["Year"],
    "Frequency": demo_data["Frequency"],
    "Satisfaction": numeric["Overall_Satisfaction"],
})
# Filter valid combos
year_freq = year_freq.dropna()
pivot = year_freq.pivot_table(values="Satisfaction", index="Year",
                               columns="Frequency", aggfunc="mean")
pivot_count = year_freq.pivot_table(values="Satisfaction", index="Year",
                                      columns="Frequency", aggfunc="count")

fig, ax = plt.subplots(figsize=(12, 7))
# Annotate with mean AND count
annot = pivot.round(2).astype(str) + "\n(n=" + pivot_count.astype(str) + ")"
sns.heatmap(pivot, annot=annot, fmt="", cmap="YlOrRd", linewidths=1,
            ax=ax, cbar_kws={"label": "Mean Satisfaction"}, vmin=3, vmax=6)
ax.set_xlabel("Library Visit Frequency", fontsize=11)
ax.set_ylabel("Year of Study", fontsize=11)
ax.set_title("Mean Satisfaction by Year × Visit Frequency\n(Numbers show mean score and sample size)",
             fontsize=13, fontweight="bold")
plt.tight_layout()
plt.savefig("chart_12_heatmap_year_freq.png", bbox_inches="tight", dpi=150)
plt.close()
print("   ✅ chart_12_heatmap_year_freq.png")

# ══════════════════════════════════════════════════════════════
# CHART 13 — Bubble Chart: Importance vs Performance vs Sample Variance
# Q: Which factors are uncertain (high variance) yet important?
# ══════════════════════════════════════════════════════════════
print("📊 Chart 13: Bubble chart (importance × performance × variance)...")
fig, ax = plt.subplots(figsize=(12, 8))
for name in likert_names:
    r, _ = stats.pearsonr(numeric[name], numeric["Overall_Satisfaction"])
    mean = numeric[name].mean()
    var = numeric[name].std()
    in_model = name in betas
    color = "#e74c3c" if in_model and betas[name] > 0 else \
            "#ffa502" if in_model else "#3498db"
    ax.scatter(mean, r, s=var * 80, c=color, edgecolors="black", linewidth=1.2, alpha=0.8, zorder=5)
    ax.annotate(short_en[name], (mean, r), textcoords="offset points",
                xytext=(12, 5), fontsize=9, fontweight="bold")

ax.set_xlabel("Performance (Mean Likert Score)", fontsize=11)
ax.set_ylabel("Importance (r with Satisfaction)", fontsize=11)
ax.set_title("Factor Map: Importance × Performance × Uncertainty\n(Bubble size = response variance (SD))",
             fontsize=13, fontweight="bold")

# Legend for colors
patches = [
    mpatches.Patch(color="#e74c3c", label="Significant positive predictor"),
    mpatches.Patch(color="#ffa502", label="Retained but non-significant"),
    mpatches.Patch(color="#3498db", label="Removed during elimination"),
]
ax.legend(handles=patches, loc="lower right", fontsize=9)
plt.tight_layout()
plt.savefig("chart_13_bubble_chart.png", bbox_inches="tight", dpi=150)
plt.close()
print("   ✅ chart_13_bubble_chart.png")

# ══════════════════════════════════════════════════════════════
# CHART 14 — Pie Charts: Key Demographics
# Q: What does our sample look like?
# ══════════════════════════════════════════════════════════════
print("📊 Chart 14: Pie charts (demographics)...")
fig, axes = plt.subplots(2, 3, figsize=(18, 11))
pie_configs = [
    ("Gender", "Gender Distribution", ["#4d96ff", "#ff6b9d", "#aaaaaa"]),
    ("School", "School Distribution", sns.color_palette("Set2", 6).as_hex()),
    ("Year", "Year of Study", ["#6bcb77", "#4d96ff", "#ffa502", "#e74c3c", "#9b59b6"]),
    ("GPA", "GPA Range", ["#e74c3c", "#f39c12", "#f1c40f", "#2ecc71", "#1e8449"]),
    ("Living", "Living Situation", ["#9b59b6", "#3498db", "#e74c3c"]),
    ("Duration", "Visit Duration", ["#1abc9c", "#2ecc71", "#f39c12", "#e74c3c"]),
]
for ax, (key, title, colors) in zip(axes.flatten(), pie_configs):
    counts = demo_data[key].value_counts()
    labels = [f"{str(x)[:20]}\n({v}, {v/len(df)*100:.1f}%)" for x, v in counts.items()]
    wedges, texts = ax.pie(counts.values, labels=None, colors=colors[:len(counts)],
                           startangle=90, wedgeprops={"edgecolor": "white", "linewidth": 2})
    ax.legend(wedges, labels, loc="center left", bbox_to_anchor=(1, 0.5), fontsize=8)
    ax.set_title(title, fontweight="bold", fontsize=12)

plt.suptitle("Sample Demographics at a Glance (N = 213)", fontsize=15, fontweight="bold", y=1.01)
plt.tight_layout()
plt.savefig("chart_14_pie_demographics.png", bbox_inches="tight", dpi=150)
plt.close()
print("   ✅ chart_14_pie_demographics.png")

# ══════════════════════════════════════════════════════════════
# CHART 15 — Histogram: Distribution of Overall Satisfaction
# Q: Is satisfaction normally distributed? Where is the center?
# ══════════════════════════════════════════════════════════════
print("📊 Chart 15: Histogram of satisfaction...")
fig, ax = plt.subplots(figsize=(10, 6))
sat = numeric["Overall_Satisfaction"].dropna()
ax.hist(sat, bins=7, color="#4d96ff", edgecolor="white", linewidth=1.5,
        alpha=0.8, density=True, label="Observed")
# Overlay normal curve
x_range = np.linspace(1, 7, 100)
mu, sigma = sat.mean(), sat.std()
ax.plot(x_range, stats.norm.pdf(x_range, mu, sigma), "r-", linewidth=2,
        label=f"Normal fit (μ={mu:.2f}, σ={sigma:.2f})")
ax.axvline(mu, color="red", linestyle="--", alpha=0.7, label=f"Mean = {mu:.2f}")
ax.axvline(sat.median(), color="green", linestyle="--", alpha=0.7, label=f"Median = {sat.median():.0f}")

# Skewness test
skew_val = sat.skew()
ax.text(0.95, 0.95, f"Skewness = {skew_val:.3f}\nKurtosis = {sat.kurtosis():.3f}\nShapiro p = {stats.shapiro(sat)[1]:.4f}",
        transform=ax.transAxes, ha="right", va="top", fontsize=10,
        bbox=dict(boxstyle="round", facecolor="wheat", alpha=0.8))

ax.set_xlabel("Overall Satisfaction Score (1–7)", fontsize=11)
ax.set_ylabel("Density", fontsize=11)
ax.set_title("Distribution of Overall Satisfaction\n(Is the data symmetric or skewed?)",
             fontsize=13, fontweight="bold")
ax.legend(fontsize=10)
plt.tight_layout()
plt.savefig("chart_15_histogram_satisfaction.png", bbox_inches="tight", dpi=150)
plt.close()
print("   ✅ chart_15_histogram_satisfaction.png")

# ══════════════════════════════════════════════════════════════
# CHART 16 — Grouped Bar: Satisfaction by Frequency × Duration
# Q: Do frequent visitors who stay longer report higher satisfaction?
# ══════════════════════════════════════════════════════════════
print("📊 Chart 16: Grouped bar (frequency × duration)...")
freq_dur = pd.DataFrame({
    "Frequency": demo_data["Frequency"],
    "Duration": demo_data["Duration"],
    "Satisfaction": numeric["Overall_Satisfaction"],
}).dropna()

# Create combined label
freq_dur["Freq_Dur"] = freq_dur["Frequency"].astype(str) + " | " + freq_dur["Duration"].astype(str)
pivot2 = freq_dur.pivot_table(values="Satisfaction", index="Frequency",
                                columns="Duration", aggfunc="mean")
pivot2_count = freq_dur.pivot_table(values="Satisfaction", index="Frequency",
                                      columns="Duration", aggfunc="count")

fig, ax = plt.subplots(figsize=(14, 7))
pivot2.plot(kind="bar", ax=ax, width=0.8, edgecolor="white", linewidth=0.8,
            color=sns.color_palette("viridis", pivot2.shape[1]))
ax.set_ylabel("Mean Satisfaction", fontsize=11)
ax.set_xlabel("Visit Frequency", fontsize=11)
ax.set_title("Satisfaction by Visit Frequency × Duration\n(How do usage patterns affect satisfaction?)",
             fontsize=13, fontweight="bold")
ax.set_xticklabels(ax.get_xticklabels(), rotation=0)
ax.legend(title="Duration per Visit", fontsize=9)

# Add value labels
for container in ax.containers:
    ax.bar_label(container, fmt="%.2f", fontsize=8, fontweight="bold")

plt.tight_layout()
plt.savefig("chart_16_grouped_bar_freq_dur.png", bbox_inches="tight", dpi=150)
plt.close()
print("   ✅ chart_16_grouped_bar_freq_dur.png")

# ══════════════════════════════════════════════════════════════
# CHART 17 — Pair Plot: Top 3 Significant Predictors vs Satisfaction
# Q: How do the three key drivers relate to each other and to satisfaction?
# ══════════════════════════════════════════════════════════════
print("📊 Chart 17: Pair plot (top 3 predictors)...")
top3 = ["Facilities", "Noise_Control", "Service_Quality"]
pair_df = numeric[top3 + ["Overall_Satisfaction"]].copy()
pair_df.columns = ["Facilities", "Noise Control", "Service Quality", "Satisfaction"]

g = sns.pairplot(pair_df, diag_kind="kde", plot_kws={"alpha": 0.4, "s": 20, "edgecolor": "white"},
                 diag_kws={"fill": True}, height=2.5)
g.figure.suptitle("Pair Plot: Top 3 Significant Predictors vs. Satisfaction\n(How do the three key drivers correlate?)",
                  fontsize=14, fontweight="bold", y=1.02)
g.savefig("chart_17_pairplot_top3.png", bbox_inches="tight", dpi=150)
plt.close()
print("   ✅ chart_17_pairplot_top3.png")

# ══════════════════════════════════════════════════════════════
# CHART 18 — Diverging Bar: Which factors are above/below neutral?
# Q: Which factors need improvement (below 4.0 neutral)?
# ══════════════════════════════════════════════════════════════
print("📊 Chart 18: Diverging bar (above/below neutral)...")
means = numeric[likert_names].mean() - 4.0  # deviation from neutral
order = means.sort_values().index.tolist()
colors_div = ["#e74c3c" if v < 0 else "#2ecc71" for v in means[order]]
short_labels = [short_en[n] for n in order]

fig, ax = plt.subplots(figsize=(11, 7))
bars = ax.barh(short_labels, means[order], color=colors_div, edgecolor="white", linewidth=1)
for bar, v in zip(bars, means[order]):
    label = f"{v:+.2f}"
    ax.text(bar.get_width() + (0.02 if v >= 0 else -0.02),
            bar.get_y() + bar.get_height() / 2,
            label, va="center", ha="left" if v >= 0 else "right",
            fontsize=10, fontweight="bold")

ax.axvline(0, color="black", linewidth=1.5)
ax.set_xlabel("Deviation from Neutral (4.0)", fontsize=11)
ax.set_title("Factors Above vs Below Neutral (4.0)\n(How far is each factor from the midpoint?)",
             fontsize=13, fontweight="bold")
ax.text(0.6, 6.5, "← Below neutral\n(Improve!)", fontsize=10, color="#e74c3c",
        fontweight="bold", ha="center")
ax.text(-0.6, 6.5, "Above neutral →\n(Doing well)", fontsize=10, color="#2ecc71",
        fontweight="bold", ha="center")
plt.tight_layout()
plt.savefig("chart_18_diverging_neutral.png", bbox_inches="tight", dpi=150)
plt.close()
print("   ✅ chart_18_diverging_neutral.png")

# ══════════════════════════════════════════════════════════════
# CHART 19 — Box Plot: Satisfaction by Living Situation
# Q: Do on-campus vs off-campus students differ in satisfaction?
# ══════════════════════════════════════════════════════════════
print("📊 Chart 19: Box plot by living situation...")
fig, axes = plt.subplots(1, 2, figsize=(16, 7))

# Left: Satisfaction by living
sns.boxplot(x=demo_data["Living"], y=numeric["Overall_Satisfaction"],
            palette="Set2", ax=axes[0], linewidth=1.2)
axes[0].set_title("Satisfaction by Living Situation", fontweight="bold", fontsize=12)
axes[0].set_xlabel("Living Situation")
axes[0].set_ylabel("Overall Satisfaction")

# Right: Key factors by living
living_order = demo_data["Living"].unique()
top3_data = []
for living in living_order:
    mask = demo_data["Living"] == living
    for factor in ["Facilities", "Noise_Control", "Service_Quality"]:
        top3_data.append({
            "Living": living,
            "Factor": short_en[factor],
            "Score": numeric.loc[mask, factor].mean()
        })
top3_df = pd.DataFrame(top3_data)
sns.barplot(data=top3_df, x="Factor", y="Score", hue="Living",
            palette="Set2", ax=axes[1], edgecolor="white")
axes[1].set_title("Top 3 Drivers by Living Situation", fontweight="bold", fontsize=12)
axes[1].set_ylim(3.5, 6)
axes[1].legend(title="Living", fontsize=9)

plt.suptitle("Does Living Situation Affect Library Satisfaction?",
             fontsize=14, fontweight="bold", y=1.01)
plt.tight_layout()
plt.savefig("chart_19_boxplot_living.png", bbox_inches="tight", dpi=150)
plt.close()
print("   ✅ chart_19_boxplot_living.png")

# ══════════════════════════════════════════════════════════════
# CHART 20 — Correlation Network: Factor Interdependencies
# Q: Which factors tend to co-occur (are correlated with each other)?
# ══════════════════════════════════════════════════════════════
print("📊 Chart 20: Correlation network...")
corr = numeric[likert_names].corr()
fig, ax = plt.subplots(figsize=(12, 10))

# Draw edges for correlations > 0.3
pos = {}
angle_step = 2 * pi / len(likert_names)
for i, name in enumerate(likert_names):
    angle = i * angle_step
    pos[name] = (1.5 * np.cos(angle), 1.5 * np.sin(angle))

# Draw connections
for i, n1 in enumerate(likert_names):
    for j, n2 in enumerate(likert_names):
        if i < j and abs(corr.loc[n1, n2]) > 0.3:
            r = corr.loc[n1, n2]
            color = "#2ecc71" if r > 0 else "#e74c3c"
            alpha = min(abs(r), 1.0)
            ax.plot([pos[n1][0], pos[n2][0]], [pos[n1][1], pos[n2][1]],
                    color=color, alpha=alpha * 0.6, linewidth=abs(r) * 4, zorder=1)
            mid_x = (pos[n1][0] + pos[n2][0]) / 2
            mid_y = (pos[n1][1] + pos[n2][1]) / 2
            ax.text(mid_x, mid_y, f"{r:.2f}", fontsize=7, ha="center", va="center",
                    color="gray", fontweight="bold")

# Draw nodes
for name in likert_names:
    x, y = pos[name]
    mean_val = numeric[name].mean()
    size = mean_val * 60
    color = "#e74c3c" if name in betas and betas[name] > 0 else \
            "#ffa502" if name in betas else "#3498db"
    ax.scatter(x, y, s=size, c=color, edgecolors="black", linewidth=1.5, zorder=5)
    ax.text(x, y - 0.25, short_en[name], ha="center", va="top", fontsize=9,
            fontweight="bold", bbox=dict(boxstyle="round,pad=0.2", facecolor="white", alpha=0.8))

ax.set_xlim(-2.5, 2.5)
ax.set_ylim(-2.5, 2.5)
ax.set_aspect("equal")
ax.axis("off")
ax.set_title("Factor Correlation Network\n(Node size = mean score, Edge = r > 0.3, Green = positive, Red = negative)",
             fontsize=13, fontweight="bold")

patches_net = [
    mpatches.Patch(color="#e74c3c", label="Significant predictor (positive β)"),
    mpatches.Patch(color="#ffa502", label="Retained but non-significant"),
    mpatches.Patch(color="#3498db", label="Removed during elimination"),
]
ax.legend(handles=patches_net, loc="lower left", fontsize=9)
plt.tight_layout()
plt.savefig("chart_20_correlation_network.png", bbox_inches="tight", dpi=150)
plt.close()
print("   ✅ chart_20_correlation_network.png")

# ══════════════════════════════════════════════════════════════
# Summary
# ══════════════════════════════════════════════════════════════
print("\n" + "=" * 60)
print("✅ All 13 new insight charts generated!")
print("=" * 60)
print("\nFiles created:")
print("  chart_8_radar_gender.png        — Factor profile by gender")
print("  chart_9_gap_analysis.png        — Importance vs Performance gap")
print("  chart_10_stacked_likert.png     — Full Likert distribution")
print("  chart_11_violin_school.png      — Satisfaction by school")
print("  chart_12_heatmap_year_freq.png  — Year × Frequency heatmap")
print("  chart_13_bubble_chart.png       — Importance × Performance × Variance")
print("  chart_14_pie_demographics.png   — Demographics pie charts")
print("  chart_15_histogram_satisfaction.png — Satisfaction distribution")
print("  chart_16_grouped_bar_freq_dur.png   — Frequency × Duration")
print("  chart_17_pairplot_top3.png      — Top 3 predictors pair plot")
print("  chart_18_diverging_neutral.png  — Above/below neutral")
print("  chart_19_boxplot_living.png     — Living situation analysis")
print("  chart_20_correlation_network.png — Factor correlation network")
