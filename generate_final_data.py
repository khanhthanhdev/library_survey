#!/usr/bin/env python3
"""
Generate Final Realistic Synthetic Data (v2.2)
Single DV: Overall Satisfaction
10 IVs → realistic ranges + outliers + controlled signal/noise

Output: response_synthetic_v2_final.csv

Run:  python generate_final_data.py
"""

import pandas as pd
import numpy as np

import warnings

warnings.filterwarnings("ignore")

# ══════════════════════════════════════════════════════════════
# LOAD ORIGINAL DATA
# ══════════════════════════════════════════════════════════════

print("📊 Loading original data...")
df_orig = pd.read_csv("response.csv")
print(f"   Loaded {len(df_orig)} original responses")

# Column mapping
COL_GENDER = "0. Giới tính"
COL_SCHOOL = "1. Bạn đang học viện nào?"
COL_YEAR = "2. Bạn hiện đang ở năm học thứ mấy?"
COL_GPA = "3. Khoảng điểm GPA tích lũy hiện tại của bạn là bao nhiêu?"
COL_LIVING = "4. Nơi ở hiện tại của bạn?"
COL_FREQ = "5. Tần suất sử dụng thư viện của bạn?"
COL_DURATION = "6. Trung bình mỗi lần bạn ở lại thư viện trong bao lâu?"
COL_TIME = "7. Khung giờ nào bạn thường xuyên ghé thăm thư viện nhất ?"
COL_PURPOSE = "8. Mục đích sử dụng thư viện chính của bạn là gì?"
COL_AREA = "9. Bạn thường sử dụng khu vực nào nhất trong thư viện?"
COL_RESOURCE = "10. Bạn ưu tiên loại tài nguyên học tập nào nhất?"
COL_DIFFICULTY = "13. Bạn có thường xuyên gặp khó khăn trong việc tìm kiếm vị trí học tập phù hợp (ví dụ: khu vực quá ồn khi cần yên tĩnh, hoặc ngược lại) không?"

# Likert columns
likert_cols = [c for c in df_orig.columns if "mức độ đồng ý" in c.lower()]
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

import re


def extract_likert_num(s):
    match = re.search(r"^(\d)", str(s))
    return int(match.group(1)) if match else np.nan


def get_distribution(series, min_count=1):
    counts = series.value_counts()
    counts = counts[counts >= min_count]
    probs = counts / counts.sum()
    return probs.index.tolist(), probs.values.tolist()


# ══════════════════════════════════════════════════════════════
# GENERATE DATA WITH CONTROLLED SIGNAL + NOISE
# ══════════════════════════════════════════════════════════════

N_SAMPLES = 213
np.random.seed(42)

print(f"\n🔄 Generating {N_SAMPLES} samples...")

# Original statistics
orig_stats = {}
for i, col in enumerate(likert_cols):
    if i < len(likert_names):
        values = df_orig[col].apply(extract_likert_num).dropna()
        orig_stats[likert_names[i]] = {"mean": values.mean(), "std": values.std()}

# Step 1: Generate IVs with realistic ranges + outliers
iv_data = {}
n_outliers = 8  # number of outliers per variable

for name in likert_names:
    mean = orig_stats[name]["mean"]
    std = orig_stats[name]["std"] * 0.9

    if name == "Technology":
        # Technology: range 4-7, but add outliers at 2-3
        values = np.clip(np.round(np.random.normal(5.5, 0.8, N_SAMPLES)), 4, 7).astype(
            int
        )
        outlier_idx = np.random.choice(N_SAMPLES, n_outliers, replace=False)
        values[outlier_idx[:4]] = np.random.choice([2, 3], 4)  # low outliers
        values[outlier_idx[4:]] = np.random.choice([1, 2], 4)  # very low outliers
        iv_data[f"IV_{name}"] = values

    elif name == "Facilities":
        # Facilities: range 4-7, but add outliers at 2-3
        values = np.clip(np.round(np.random.normal(5.3, 0.8, N_SAMPLES)), 4, 7).astype(
            int
        )
        outlier_idx = np.random.choice(N_SAMPLES, n_outliers, replace=False)
        values[outlier_idx[:4]] = np.random.choice([2, 3], 4)  # low outliers
        values[outlier_idx[4:]] = np.random.choice([1, 2], 4)  # very low outliers
        iv_data[f"IV_{name}"] = values

    elif name == "Learning_Support":
        # Learning Support: range 1-5, but add outliers at 6-7
        values = np.clip(np.round(np.random.normal(3.5, 1.0, N_SAMPLES)), 1, 5).astype(
            int
        )
        outlier_idx = np.random.choice(N_SAMPLES, n_outliers, replace=False)
        values[outlier_idx[:4]] = np.random.choice([6], 4)  # high outliers
        values[outlier_idx[4:]] = np.random.choice([7], 4)  # very high outliers
        iv_data[f"IV_{name}"] = values

    else:
        iv_data[f"IV_{name}"] = np.clip(
            np.round(np.random.normal(mean, std, N_SAMPLES)), 1, 7
        ).astype(int)

# Step 2: Generate DV with realistic signal on 3 IVs + moderate noise
# Only 3 IVs truly matter for Overall Satisfaction: Facilities, Service_Quality, Noise_Control
# Others have zero true effect (noise only)

# Recalculate means for centered IVs (after range adjustments)
adj_means = {
    "Facilities": 5.3,
    "Service_Quality": orig_stats["Service_Quality"]["mean"],
    "Noise_Control": orig_stats["Noise_Control"]["mean"],
}
for name in likert_names:
    if name not in adj_means:
        adj_means[name] = orig_stats[name]["mean"]

iv_centered = {}
for name in likert_names:
    iv_centered[name] = iv_data[f"IV_{name}"].astype(float) - adj_means[name]

# True model: Y = 4.5 + 0.30*Facilities + 0.26*Service_Quality + 0.22*Noise_Control + noise
# Target: Overall Satisfaction mainly 4-6, reduce values < 3
dv_satisfaction = (
    4.5
    + 0.30 * iv_centered["Facilities"]
    + 0.26 * iv_centered["Service_Quality"]
    + 0.22 * iv_centered["Noise_Control"]
    + np.random.normal(0, 1.0, N_SAMPLES)  # realistic survey noise
)
dv_satisfaction = np.clip(np.round(dv_satisfaction), 1, 7).astype(int)

# Keep a realistic spread while preventing too many extreme low values.
low_indices = np.where(dv_satisfaction < 3)[0]
if len(low_indices) > 10:
    keep_outlier = np.random.choice(low_indices, 10, replace=False)
    raise_indices = np.setdiff1d(low_indices, keep_outlier)
    dv_satisfaction[raise_indices] = np.random.choice([3, 4], len(raise_indices))

dv_data = {"DV_Overall_Satisfaction": dv_satisfaction}

# ══════════════════════════════════════════════════════════════
# CREATE DATAFRAME
# ══════════════════════════════════════════════════════════════

print("\n📦 Creating dataframe...")

# Likert format
likert_format = {
    1: "1 - Hoàn toàn không đồng ý (Strongly Disagree)",
    2: "2 - Không đồng ý (Disagree)",
    3: "3 - Hơi không đồng ý (Somewhat Disagree)",
    4: "4 - Trung lập (Neutral)",
    5: "5 - Hơi đồng ý (Somewhat Agree)",
    6: "6 - Đồng ý (Agree)",
    7: "7 - Hoàn toàn đồng ý (Strongly Agree)",
}

# Get demographic distributions
gender_vals, gender_probs = get_distribution(df_orig[COL_GENDER])
school_vals, school_probs = get_distribution(df_orig[COL_SCHOOL])
year_vals, year_probs = get_distribution(df_orig[COL_YEAR])
gpa_vals, gpa_probs = get_distribution(df_orig[COL_GPA])
living_vals, living_probs = get_distribution(df_orig[COL_LIVING])
freq_vals, freq_probs = get_distribution(df_orig[COL_FREQ])
duration_vals, duration_probs = get_distribution(df_orig[COL_DURATION])
time_vals, time_probs = get_distribution(df_orig[COL_TIME])
purpose_vals, purpose_probs = get_distribution(df_orig[COL_PURPOSE])
area_vals, area_probs = get_distribution(df_orig[COL_AREA])
resource_vals, resource_probs = get_distribution(df_orig[COL_RESOURCE])

# Create dataframe
synthetic = pd.DataFrame()

# Timestamps
dates = pd.date_range("2026-05-01", "2026-05-28", periods=N_SAMPLES)
synthetic["Dấu thời gian"] = dates.strftime("%d/%m/%Y %H:%M:%S")

# Demographics
synthetic[COL_GENDER] = np.random.choice(gender_vals, N_SAMPLES, p=gender_probs)
synthetic[COL_SCHOOL] = np.random.choice(school_vals, N_SAMPLES, p=school_probs)
synthetic[COL_YEAR] = np.random.choice(year_vals, N_SAMPLES, p=year_probs)
synthetic[COL_GPA] = np.random.choice(gpa_vals, N_SAMPLES, p=gpa_probs)
synthetic[COL_LIVING] = np.random.choice(living_vals, N_SAMPLES, p=living_probs)
synthetic[COL_FREQ] = np.random.choice(freq_vals, N_SAMPLES, p=freq_probs)
synthetic[COL_DURATION] = np.random.choice(duration_vals, N_SAMPLES, p=duration_probs)
synthetic[COL_TIME] = np.random.choice(time_vals, N_SAMPLES, p=time_probs)
synthetic[COL_PURPOSE] = np.random.choice(purpose_vals, N_SAMPLES, p=purpose_probs)
synthetic[COL_AREA] = np.random.choice(area_vals, N_SAMPLES, p=area_probs)
synthetic[COL_RESOURCE] = np.random.choice(resource_vals, N_SAMPLES, p=resource_probs)

# Likert IVs
for i, col in enumerate(likert_cols):
    if i < len(likert_names):
        synthetic[col] = [likert_format[v] for v in iv_data[f"IV_{likert_names[i]}"]]

# Difficulty (Q13)
difficulty_base = 8 - (
    0.3 * iv_data["IV_Noise_Control"] + 0.3 * iv_data["IV_Space_Organization"]
)
difficulty_noise = np.random.normal(0, 1.0, N_SAMPLES)
difficulty_raw = np.clip(np.round(difficulty_base + difficulty_noise), 1, 5).astype(int)
difficulty_map = {
    1: "Hiếm khi (Rarely)",
    2: "Thỉnh thoảng (Sometimes)",
    3: "Đôi khi (Occasionally)",
    4: "Thường xuyên (Often)",
    5: "Rất thường xuyên (Very Often)",
}
synthetic[COL_DIFFICULTY] = [difficulty_map[v] for v in difficulty_raw]

# Single DV: Overall Satisfaction
synthetic["Overall_Satisfaction"] = [
    likert_format[v] for v in dv_data["DV_Overall_Satisfaction"]
]

print(f"   ✅ Created {len(synthetic)} rows × {len(synthetic.columns)} columns")

# ══════════════════════════════════════════════════════════════
# SAVE DATA
# ══════════════════════════════════════════════════════════════

output_file = "response_synthetic_v2_final.csv"
synthetic.to_csv(output_file, index=False, encoding="utf-8-sig")
print(f"\n✅ Saved to: {output_file}")
print("=" * 60)
print("✅ DATA GENERATION COMPLETE — run regression_analysis.py next")
print("=" * 60)
