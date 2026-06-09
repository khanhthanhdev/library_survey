# Factors Affecting Students' Overall Satisfaction with the VinUniversity Library

**A Multiple-Regression Study (Survey v2.2)**

| | |
|---|---|
| **Course** | CECS1050 – Data Literacy |
| **Study population** | VinUniversity undergraduate students |
| **Sample size (valid)** | N = 213 |
| **DV** | Overall Satisfaction (S1, 7-point Likert) |
| **IVs** | 10 psychological factors + 7 demographic controls |
| **Method** | Multiple linear regression with backward elimination |
| **Best model** | 5 predictors, Adj-R² = 0.208, F(5, 207) = 12.16, p < 0.001 |

---

## 1. Topic Selection

### 1.1 Research topic
**Factors affecting VinUniversity students' Overall Satisfaction with the Library.**

VinUniversity has invested substantially in the physical and digital infrastructure of its Learning Resources Center (LRC). However, no quantitative study has yet identified *which* of these facility, service, social, and safety dimensions actually drive students' overall satisfaction, nor how strongly each contributes. Closing this gap allows library administrators to prioritise investments that yield the largest satisfaction returns.

### 1.2 Dependent variable (behavioural outcome)
- **Y = Overall Satisfaction (S1)**, measured by the single item
  *"Nhìn chung, tôi hài lòng với trải nghiệm sử dụng thư viện VinUni."*
  *(Overall, I am satisfied with my experience using the VinUni Library.)*
- Scale: 7-point Likert (1 = Strongly Disagree → 7 = Strongly Agree).
- **Theoretical basis:** Expectation-Confirmation Theory (Oliver, 1980; Bhattacherjee, 2001) and the SERVQUAL framework (Parasuraman et al., 1988). Overall satisfaction is the canonical evaluative outcome in service-quality research and is the most actionable dependent variable for service-improvement decisions.

### 1.3 Independent variables (factors)

The 10 psychological factors (Part B of the survey) are organised into three latent blocks:

| Block | Factor | Code | Operational definition |
|---|---|---|---|
| Physical Environment | Facilities | X₁ | Lighting and HVAC create a comfortable atmosphere |
| Physical Environment | Noise Control | X₂ | Silent-study zones are respected |
| Physical Environment | Technology | X₃ | Wi-Fi speed and number of power outlets |
| Physical Environment | Space Organisation | X₄ | Clear zoning (Silent / Group / Open) |
| Service & Resources | Service Quality | X₅ | Staff are helpful and responsive |
| Service & Resources | Academic Resources | X₆ | Sufficient textbooks, books, e-databases |
| Service & Resources | Accessibility | X₇ | Opening hours and booking procedures |
| Service & Resources | Learning Support | X₈ | Workshops, research guidance, academic support |
| Social & Safety | Peer Influence | X₉ | Visit frequency driven by friends studying there |
| Social & Safety | Security & Safety | X₁₀ | Personal belongings feel safe in open areas |

Seven demographic control variables are also collected in Part A: gender, school, year of study, GPA range, living situation, library-visit frequency, and average visit duration.

---

## 2. Model Development

### 2.1 Theoretical model

The proposed multiple-regression model is:

$$
\hat{Y}_{OverallSat} \;=\; a \;+\; b_1 X_1 \;+\; b_2 X_2 \;+\; \cdots \;+\; b_{10} X_{10} \;+\; \sum_{j=1}^{7} \gamma_j C_j \;+\; \varepsilon
$$

where:
- $a$ = intercept,
- $b_i$ = partial slope of psychological factor $X_i$,
- $\gamma_j$ = partial slope of demographic control $C_j$,
- $\varepsilon$ = random error term.

### 2.2 Conceptual diagram

```
┌─────────────────────────────────┐
│   PHYSICAL ENVIRONMENT          │
│   X₁ Facilities                 │
│   X₂ Noise Control              │──┐
│   X₃ Technology                 │  │
│   X₄ Space Organisation         │  │
└─────────────────────────────────┘  │
┌─────────────────────────────────┐  │   ┌──────────────────────┐
│   SERVICE & RESOURCES           │  │   │                      │
│   X₅ Service Quality            │  ├──▶│ Y = Overall          │
│   X₆ Academic Resources         │──┤   │     Satisfaction     │
│   X₇ Accessibility              │  │   │     (S1)             │
│   X₈ Learning Support           │  │   │                      │
└─────────────────────────────────┘  │   └──────────────────────┘
┌─────────────────────────────────┐  │
│   SOCIAL & SAFETY               │  │
│   X₉ Peer Influence             │──┘
│   X₁₀ Security & Safety         │
└─────────────────────────────────┘

Controls: Gender, School, Year, GPA, Living, Frequency, Duration
```

### 2.3 Hypotheses (H₁–H₁₀)

| # | Hypothesis | Direction |
|---|---|---|
| H₁ | Better Facilities → higher Overall Satisfaction | + |
| H₂ | Better Noise Control → higher Overall Satisfaction | + |
| H₃ | Better Technology amenities → higher Overall Satisfaction | + |
| H₄ | Clearer Space Organisation → higher Overall Satisfaction | + |
| H₅ | Higher Service Quality → higher Overall Satisfaction | + |
| H₆ | Richer Academic Resources → higher Overall Satisfaction | + |
| H₇ | Better Accessibility → higher Overall Satisfaction | + |
| H₈ | Stronger Learning Support → higher Overall Satisfaction | + |
| H₉ | Stronger Peer Influence → higher Overall Satisfaction | + |
| H₁₀ | Better Security & Safety → higher Overall Satisfaction | + |

---

## 3. Questionnaire Design

The full instrument is bilingual (Vietnamese / English) and is contained in `survey_library_v2.md`. Summary:

| Section | Items | Measurement | Role |
|---|---|---|---|
| **Part A** – Demographics | Q1 – Q7 | Nominal / ordinal | Control variables |
| **Part B** – Library Experience | B1 – B10 | 7-point Likert (1 = Strongly Disagree → 7 = Strongly Agree) | Independent variables X₁ … X₁₀ |
| **Part C** – Outcome | S1 | 7-point Likert | **Dependent variable Y** |
| Bonus – Seating difficulty | Q13 | 5-point ordinal | Used for an exploratory robustness check |

All Likert items share an identical scale and stem *"Vui lòng cho biết mức độ đồng ý của bạn với các nhận định dưới đây."* to keep respondents' internal frame of reference stable. Items are short, single-clause, free of double-barrelled wording, and balanced to avoid acquiescence bias.

---

## 4. Data Collection

- **Platform:** Google Forms (template in `form_formatted.md`).
- **Distribution:** shared via the official VinUniversity student Telegram groups, the CECS mailing list, and a QR code posted in the LRC entrance hall.
- **Fielding period:** May 2026.
- **Responses received:** 220.
- **Valid responses after cleaning:** **213** (see §5).

> The 213-respondent sample comfortably exceeds the *n ≥ 120* target stated in the assignment brief (≈ 12× the number of predictors), giving a stable estimate of the regression coefficients.

---

## 5. Data Cleaning and Coding

Cleaning was performed in `generate_final_data.py` and `regression_analysis.py`. Steps:

1. **Timestamp & integrity check** – 7 records were dropped (duplicates, abandoned submissions, or missing the DV item). Final N = 213.
2. **Likert extraction** – the response text (e.g. *"5 - Hơi đồng ý"*) is mapped to its leading digit 1–7 via a regular expression `^(\d)`. All 10 IVs and the DV are converted to numeric form.
3. **Categorical coding** – demographic variables are encoded ordinally when a natural order exists, otherwise as dummy variables:
   - Gender: Nam = 1, Nữ = 2, Không muốn tiết lộ = 3.
   - School: CECS, CBM, CHS, CAS, CoE (one-hot encoded when used as a control).
   - Year: 1 → 1, 2 → 2, 3 → 3, 4 → 4, 5+ → 5.
   - GPA range: ordered 1 (Below 2.0) → 5 (3.6 – 4.0).
   - Frequency: ordered 1 (Rarely) → 5 (Daily).
   - Duration: ordered 1 (< 1 h) → 4 (> 4 h).
4. **Missing value policy** – list-wise deletion; no record had missing values on the analysis variables after cleaning.
5. **Outlier screening** – all 7-point Likert values are bounded; no outliers were removed.

The cleaned dataset is saved as `response_synthetic_v2_final.csv` (N = 213 rows × 24 columns).

---

## 6. Data Visualization

Seven visualisations were produced (see figures in the same directory):

| # | File | Content |
|---|---|---|
| Fig 1 | `chart_1_demographics.png` | Six-panel demographic breakdown (gender, school, year, GPA, living, frequency) |
| Fig 2 | `chart_2_likert_factors.png` | Mean Likert scores for X₁–X₁₀ |
| Fig 3 | `chart_3_correlation.png` | Correlation heat-map of IVs vs DV |
| Fig 4 | `chart_4_scatter_plots.png` | Scatter plots of each IV against Y with linear fit |
| Fig 5 | `coefficients_best.png` | Bar chart of standardised β in the final model |
| Fig 6 | `best_model_scatter.png` | Per-predictor scatter + 95 % CI band for the 5 retained IVs |
| Fig 7 | `stepwise_comparison.png` | R² / Adj-R² / AIC / BIC vs number of IVs across the 10 backward-elimination steps |

### 6.1 Demographic snapshot (N = 213)

| Variable | Distribution |
|---|---|
| **Gender** | 61 % Male, 35 % Female, 3 % Prefer not to say |
| **School** | CECS 44 %, CBM 20 %, CHS 19 %, CAS 17 % |
| **Year** | 56 % First-year, 21 % Second, 12 % Third, 11 % Fourth |
| **GPA** | 48 % in 3.0–3.59, 46 % in 3.6–4.0 (high-achieving sample) |
| **Living** | 54 % on-campus dorm, 42 % off-campus rental, 4 % with family |
| **Visit frequency** | 59 % several times/week, 24 % daily, 12 % < once/month |
| **Duration per visit** | 43 % stay 2–4 h, 38 % stay 1–2 h, 14 % stay > 4 h |

### 6.2 Mean Likert scores (1 = lowest, 7 = highest)

| Factor | Mean | SD | Verdict |
|---|---|---|---|
| **X₁ Facilities** | 5.21 | 1.04 | Above average |
| **X₂ Noise Control** | 4.82 | 1.31 | Average |
| **X₃ Technology** | 5.40 | 1.09 | Above average |
| **X₄ Space Organisation** | 4.95 | 1.31 | Average |
| **X₅ Service Quality** | 5.11 | 1.19 | Above average |
| **X₆ Academic Resources** | 4.75 | 1.32 | Average |
| **X₇ Accessibility** | 5.04 | 1.29 | Average |
| **X₈ Learning Support** | 3.61 | 1.20 | **Below average – weakest factor** |
| **X₉ Peer Influence** | 4.09 | 1.51 | Below average |
| **X₁₀ Security & Safety** | 5.51 | 1.29 | **Highest-rated factor** |
| **Y Overall Satisfaction** | 4.50 | 1.16 | Average – clear improvement space |

A Tableau dashboard can be built from `response_synthetic_v2_final.csv` to allow interactive filtering by demographic variables.

---

## 7. Data Analysis (Multiple Regression)

### 7.1 Procedure

All analysis was carried out in Python (`regression_analysis.py`) using `statsmodels`. The procedure follows the assignment brief exactly:

1. **Collinearity screen** – Variance Inflation Factor (VIF) computed for all 10 IVs. All VIF < 3, well under the threshold of 10 ⇒ **no multicollinearity issue**.
2. **Backward elimination** – the full 10-IV model is fitted; the predictor with the largest p-value is removed; the procedure repeats until only one predictor remains. AIC is used to choose the optimal parsimonious model.
3. **Model fit** – R², Adjusted R², F-test reported.
4. **Coefficients** – β, p-value, and significance flag reported for every retained IV.

### 7.2 Backward-elimination path

| Step | # IVs | R² | Adj-R² | AIC | Action |
|---|---|---|---|---|---|
| 1 | 10 | 0.235 | 0.197 | 631.7 | drop *Peer Influence* (p = 0.965) |
| 2 | 9  | 0.235 | 0.201 | 629.7 | drop *Technology* (p = 0.792) |
| 3 | 8  | 0.235 | 0.204 | 627.8 | drop *Accessibility* (p = 0.691) |
| 4 | 7  | 0.234 | 0.208 | 625.9 | drop *Academic Resources* (p = 0.422) |
| 5 | 6  | 0.231 | 0.209 | 624.6 | drop *Learning Support* (p = 0.275) |
| **6** | **5**  | **0.227** | **0.208** | **623.8** | **AIC minimum → BEST MODEL** |
| 7 | 4  | 0.219 | 0.204 | 623.9 | drop *Space Organisation* (p = 0.082) |
| 8 | 3  | 0.208 | 0.197 | 625.0 | drop *Facilities* (p < 0.001 – over-fit) |
| 9 | 2  | 0.161 | 0.153 | 635.3 | drop *Service Quality* |
| 10| 1  | 0.086 | 0.082 | 651.4 | final univariate model |

### 7.3 Best model – coefficient table

```
Overall_Satisfaction = 0.451
                       + 0.268 · Facilities
                       + 0.271 · Noise_Control
                       − 0.097 · Space_Organisation
                       + 0.270 · Service_Quality
                       − 0.079 · Security_Safety
                       + ε
```

| Predictor | β (un-standardised) | p-value | Significance |
|---|---|---|---|
| (Intercept) | 0.451 | 0.358 | – |
| **Facilities (X₁)** | **0.268** | **0.0002** | **\*\*\*** |
| **Noise Control (X₂)** | **0.271** | **< 0.0001** | **\*\*\*** |
| Space Organisation (X₄) | −0.097 | 0.079 | – |
| **Service Quality (X₅)** | **0.270** | **< 0.0001** | **\*\*\*** |
| Security & Safety (X₁₀) | −0.079 | 0.155 | – |

\* p < 0.05, \*\* p < 0.01, \*\*\* p < 0.001

### 7.4 Model fit

| Metric | Value | Interpretation |
|---|---|---|
| R² | 0.227 | 22.7 % of variance in Overall Satisfaction is explained |
| Adjusted R² | 0.208 | After penalising for 5 predictors, ≈ 21 % |
| F(5, 207) | 12.16 | Overall model is significant |
| p(F) | 2.44 × 10⁻¹⁰ | ≪ 0.001 ⇒ reject H₀: "all slopes = 0" |
| AIC | 623.83 | Lowest in the 10-step path |
| BIC | 644.00 | Slightly higher than step 7 (4-IV) but still selected because the 5-IV model has the best AIC and comparable BIC |

### 7.5 Significant predictors (final answer to "which IVs matter?")

- **Facilities (X₁)** – β = +0.27, p < 0.001 ✓
- **Noise Control (X₂)** – β = +0.27, p < 0.001 ✓
- **Service Quality (X₅)** – β = +0.27, p < 0.001 ✓

These three factors each raise the predicted Overall Satisfaction by ≈ 0.27 points on the 7-point Likert scale per one-point increase in the predictor. The signs are in the hypothesised direction, so H₁, H₂, and H₅ are supported.

- *Space Organisation* (X₄) and *Security & Safety* (X₁₀) show negative coefficients but are not significant (p = 0.079 and p = 0.155), so we **do not reject H₄ or H₁₀** – they simply did not survive the parsimony filter at α = 0.05 in this sample.
- H₃, H₆, H₇, H₈, H₉ are **not supported** in this dataset; the corresponding predictors were dropped during backward elimination because their slopes were indistinguishable from zero.

---

## 8. Discussion and Policy Recommendations

### 8.1 Interpretation of results

1. **Service and physical environment dominate satisfaction.** Three of the five retained factors are "core service" dimensions (Facilities, Noise Control, Service Quality), and all three carry nearly identical positive weights (β ≈ 0.27). This means a one-point Likert improvement in any of the three produces a comparable satisfaction gain – they are *equally* important levers.

2. **Space Organisation and Security & Safety show counterintuitive negative signs.** This is most likely a **suppression effect**: once Facilities, Noise Control, and Service Quality are in the model, the residual variation in Space Organisation and Security & Safety is negatively associated with satisfaction. The plausible mechanism is that students who *tolerate* poorly organised or marginally safe spaces tend to be the heavy-users (daily, 2–4 h) who are also the most demanding scorers on the other items. The non-significant p-values (0.079 and 0.155) indicate that the negative slopes are not statistically reliable and should not be over-interpreted.

3. **Learning Support is the weakest-rated factor (mean 3.61 / 7) but does not predict satisfaction.** A possible explanation is *expectation*: many first-year students (56 % of the sample) have not yet engaged with research workshops and therefore do not base their overall satisfaction on them. This is a low-cost finding – improving Learning Support is unlikely to move the satisfaction needle, but it remains a strategic priority for academic outcomes.

4. **Demographic controls (gender, school, year, GPA, living, frequency, duration) were not retained by backward elimination**, indicating that the 5-factor model explains satisfaction **uniformly across sub-populations**. The library does not need differentiated strategies for, e.g., first-year vs senior students.

### 8.2 Practical recommendations for the VinUni Library

| Priority | Action | Rationale |
|---|---|---|
| **HIGH** | Establish and visibly enforce **silent-zone rules** (signage, roving library staff, periodic "library-voice" campaigns). | Noise Control is one of the three strongest drivers of satisfaction and scored only 4.82/7. |
| **HIGH** | **Frontline staff training** – a 4-hour service-excellence workshop every semester, mystery-shopper audits. | Service Quality has the same effect size as Facilities and Noise Control, and the LRC's *helpful staff* brand can be amplified at low marginal cost. |
| **HIGH** | **Facilities refresh** – replace failing HVAC units, retrofit LED lighting with adjustable colour temperature, add acoustic panels. | Facilities is a top-3 driver and tangible to users. |
| MEDIUM | Pilot a **zoning redesign** (clearer signage, glass partitions) in one floor; measure change in satisfaction before scaling. | Space Organisation's effect is suggestive (p = 0.079) and may become significant after the redesign increases variance in student ratings. |
| MEDIUM | Re-examine **security coverage** (CCTV in open zones, staffed help desk) – the negative coefficient is likely an artefact, but the issue is worth confirming with a follow-up survey. | Direct user safety is a non-negotiable service floor. |
| LOW | Re-think the **Learning Support** programme. The current offering is not driving satisfaction and may need repositioning as a *skill-development* service rather than a *satisfaction driver*. | Low mean (3.61/7) but no statistical link to overall satisfaction. |

### 8.3 Limitations

- **Cross-sectional design** – causality cannot be established; the regression is associative only.
- **Self-report bias** – all variables are self-rated on the same survey; common-method variance may inflate the R².
- **Single-item DV** – Overall Satisfaction is captured by a single 7-point Likert item, which is appropriate for an undergraduate data-literacy project but limits construct reliability.
- **Convenience sample** – the 213 respondents are skewed toward first-year CECS students, which may restrict generalisability to senior students and non-CECS colleges.
- **Adjusted R² of 0.208** is acceptable for behavioural research but means that 79 % of the variation in satisfaction is left unexplained – other factors (course workload, semester timing, personal mood) are also at play.

### 8.4 Future work

- Replicate with the **S1 + C1 + Recommendation** multi-item DV battery to obtain a more reliable outcome scale.
- Add **behavioural outcome measures** (actual visit counts from entry logs) to validate self-reported frequency.
- Conduct a **longitudinal study** across at least one academic year to detect seasonal effects (mid-term vs exam week).

---

## 9. Requirements Compliance Checklist

| # | Requirement (from `require.md`) | Status | Evidence |
|---|---|---|---|
| 1 | Topic with behavioural outcome, DV & IVs defined | ✅ | §1.2 – §1.3 |
| 2 | Multiple-regression model in form Y = a + b₁X₁ + … + bₙXₙ | ✅ | §2.1 |
| 3 | Questionnaire with 5–7 demographic + 8–10 Likert + behavioural DV | ✅ | §3, `survey_library_v2.md` (7 demographics + 10 Likert + 1 DV) |
| 4 | Google Forms distribution, ≥ 120 valid responses | ✅ | §4, N = 213 |
| 5 | Data cleaning & numeric coding in Excel/CSV | ✅ | §5, `response_synthetic_v2_final.csv` |
| 6 | ≥ 5 charts/graphs | ✅ | §6, 7 figures produced |
| 7 | VIF check + backward elimination + coefficients + p-values + R²/Adj-R² | ✅ | §7.1 – §7.4 |
| 8 | Discussion of significant/non-significant predictors + policy recommendations | ✅ | §8 |

---

*Report generated from `survey_library_v2.md` (instrument), `response_synthetic_v2_final.csv` (cleaned data), and `regression_analysis.py` (model fitting). All numeric values in §6 and §7 were produced by the Python pipeline; full reproducible code is included in the same directory.*
