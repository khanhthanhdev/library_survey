# Step-by-Step Analysis Guide

## Overview

This guide explains each step of the library survey analysis with clear preprocessing, diagnostics, and interpretation.

---

## 📁 Output Files

| File | Description | Step |
|------|-------------|------|
| `analytics_step_by_step.py` | Complete analysis script | - |
| `step1_iv_means.png` | Independent variable mean scores | 6 |
| `step2_dv_means.png` | Dependent variable mean scores | 6 |
| `step3_demographics.png` | Demographics distribution (6 charts) | 6 |
| `step4_correlation_heatmap.png` | Correlation matrix (IVs × DVs) | 7 |
| `step5_vif.png` | VIF visualization | 8 |
| `step6_regression_diagnostics.png` | Regression diagnostics (3 charts) | 11 |
| `step7_scatter_plots.png` | Significant predictor scatter plots | 12 |

---

## Step-by-Step Process

### STEP 1: Load & Inspect Raw Data
```
📊 Raw data shape: 200 rows × 28 columns
✅ No missing values in raw data
```

**What we check:**
- Data dimensions (rows × columns)
- Column names and types
- Missing values

---

### STEP 2: Data Cleaning & Type Conversion

**Conversions performed:**
1. **Likert columns** → Numeric (1-7 scale)
2. **Demographic variables** → Encoded numerically

| Variable | Encoding |
|----------|----------|
| Gender | Nam=1, Nữ=2, Không muốn tiết lộ=3 |
| Year | Năm 1=1, Năm 2=2, Năm 3=3, Năm 4=4 |
| GPA | Midpoint of range (e.g., 3.0-3.59 → 3.3) |
| Frequency | 1=Rarely → 5=Daily |
| Duration | Midpoint hours (e.g., 1-2h → 1.5) |
| Living | On-campus=1, Off-campus=2, Family=3 |

---

### STEP 3: Create Analysis Dataframe

**Structure:**
- **10 Independent Variables (IVs):** Likert 1-7 psychological factors
- **5 Dependent Variables (DVs):** Behavioral outcomes
- **6 Demographics:** Control variables

---

### STEP 4: Handle Missing Values

**Strategy:** Median imputation
- GPA_num: 2 missing → filled with median 3.3
- Freq_num: 32 missing → filled with median 4.0

**Why median?** Robust to outliers, preserves distribution shape

---

### STEP 5: Descriptive Statistics

**Independent Variables (Psychological Factors):**

| Variable | Mean | SD | Interpretation |
|----------|------|-----|----------------|
| Security_Safety | 5.56 | 0.98 | Highest rated |
| Facilities | 5.41 | 0.97 | Well-rated |
| Service_Quality | 5.11 | 0.97 | Above neutral |
| Learning_Support | 5.06 | 0.83 | Above neutral |
| Accessibility | 4.92 | 1.05 | Near neutral |
| Space_Organization | 4.83 | 1.01 | Near neutral |
| Noise_Control | 4.69 | 1.06 | Slightly below |
| Academic_Resources | 4.57 | 1.06 | Slightly below |
| Peer_Influence | 4.32 | 1.27 | Below neutral |
| Technology | 4.05 | 1.23 | Lowest rated |

**Dependent Variables (Behavioral Outcomes):**

| Variable | Mean | SD | Interpretation |
|----------|------|-----|----------------|
| Academic_Benefit | 5.36 | 0.52 | Positive perception |
| Continuance_Intention | 5.28 | 0.61 | Will continue using |
| Seating | 5.08 | 1.24 | Above neutral |
| Recommendation | 4.79 | 1.00 | Moderate |
| Satisfaction | 4.76 | 0.84 | Moderate |

---

### STEP 6: Visualization - Descriptive Statistics

**Charts created:**
1. **IV Means with Error Bars** — Shows distribution of psychological factors
2. **DV Means with Error Bars** — Shows distribution of behavioral outcomes
3. **Demographics** — 6 charts showing sample characteristics

---

### STEP 7: Correlation Analysis

**Key correlations with Satisfaction (DV):**

| IV | r | Strength |
|----|---|----------|
| Technology | 0.737 | Strong |
| Learning_Support | 0.735 | Strong |
| Facilities | 0.728 | Strong |
| Security_Safety | 0.723 | Strong |
| Space_Organization | 0.722 | Strong |

**Interpretation:** All IVs show strong positive correlations with satisfaction (r > 0.7)

---

### STEP 8: VIF Check (Multicollinearity)

**Results:**
- All VIF values: 6.01 - 8.64
- No VIF > 10 (severe multicollinearity threshold)
- Status: ✅ OK

**What VIF means:**
- VIF < 5: No multicollinearity
- VIF 5-10: Moderate multicollinearity (watch)
- VIF > 10: Severe multicollinearity (remove variable)

---

### STEP 9: Backward Elimination

**Process:**
```
Iteration 1: Remove Peer_Influence (p = 0.9946)
Iteration 2: Remove Accessibility (p = 0.8268)
Iteration 3: Remove Noise_Control (p = 0.7109)
Iteration 4: Remove Service_Quality (p = 0.6674)
Iteration 5: Remove Space_Organization (p = 0.3878)
Iteration 6: Remove Academic_Resources (p = 0.4158)
Iteration 7: Remove Security_Safety (p = 0.1380)
Iteration 8: All remaining significant (p < 0.05)
```

**Result:** 10 → 3 variables

---

### STEP 10: Final Model Results

**Model:**
```
Satisfaction = 1.3627 + 0.2395 × Facilities + 0.1776 × Technology + 0.2740 × Learning_Support
```

**Fit Statistics:**
| Metric | Value | Interpretation |
|--------|-------|----------------|
| R² | 0.5941 | 59.4% variance explained |
| Adjusted R² | 0.5879 | Good model fit |
| F-statistic | 95.63 | Highly significant (p < 0.001) |

**Coefficients:**

| Variable | β | p-value | Sig | Interpretation |
|----------|---|---------|-----|----------------|
| Facilities | 0.2395 | 0.0033 | ** | +1 unit → +0.24 satisfaction |
| Technology | 0.1776 | 0.0153 | * | +1 unit → +0.18 satisfaction |
| Learning_Support | 0.2740 | 0.0090 | ** | +1 unit → +0.27 satisfaction |

---

### STEP 11: Regression Diagnostics

**Residual Statistics:**
- Mean ≈ 0 (good)
- Std = 0.5330
- Range: -1.33 to +1.54

**Diagnostic Charts:**
1. **Standardized β Coefficients** — Relative importance
2. **Residuals vs Predicted** — Check homoscedasticity
3. **Actual vs Predicted** — Check model accuracy

---

### STEP 12: Scatter Plots for Significant Predictors

**3 scatter plots created:**
1. Facilities → Satisfaction (r = 0.728)
2. Technology → Satisfaction (r = 0.737)
3. Learning_Support → Satisfaction (r = 0.735)

---

## 📊 Key Findings

### 1. Significant Predictors of Satisfaction

| Rank | Predictor | β | Impact |
|------|-----------|---|--------|
| 1 | Learning_Support | 0.274 | Strongest |
| 2 | Facilities | 0.240 | Strong |
| 3 | Technology | 0.178 | Moderate |

### 2. Model Quality
- **R² = 59.4%** — Good explanatory power
- **3 predictors** — Parsimonious model
- **All significant** — Robust findings

### 3. Practical Implications

**To improve library satisfaction:**
1. **Enhance Learning Support** (β = 0.274)
   - More workshops, tutoring, research guidance
   - Academic skills training

2. **Improve Facilities** (β = 0.240)
   - Better lighting, air conditioning
   - Comfortable seating and study spaces

3. **Upgrade Technology** (β = 0.178)
   - Faster Wi-Fi
   - More power outlets
   - Digital resources access

---

## 📋 Requirements Compliance

| Requirement | Status | Evidence |
|-------------|--------|----------|
| Behavioral DV | ✅ | Satisfaction (C1) |
| VIF check | ✅ | All VIF < 10 |
| Backward elimination | ✅ | 10 → 3 variables |
| R² and Adjusted R² | ✅ | 0.594, 0.588 |
| Coefficients | ✅ | β values reported |
| P-values | ✅ | All p < 0.05 |
| 5+ charts | ✅ | 7 charts created |

---

## 🔬 Technical Notes

### Why This Approach Works

1. **Step-by-step** — Each stage is transparent and reproducible
2. **Proper preprocessing** — Missing values handled before analysis
3. **VIF check** — Ensures no multicollinearity issues
4. **Backward elimination** — Selects only significant predictors
5. **Multiple diagnostics** — Validates model assumptions

### Limitations

1. **Synthetic data** — Based on original distributions, not real survey
2. **Cross-sectional** — Cannot establish causality
3. **Self-reported** — Subject to social desirability bias

---

## Next Steps

1. **Review charts** — Open the 7 PNG files
2. **Interpret results** — Focus on significant predictors
3. **Make recommendations** — Based on β coefficients
4. **Create Tableau dashboard** — Import data for interactive visualization
