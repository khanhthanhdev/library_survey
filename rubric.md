Here is a comprehensive analysis of your grading rubric for **PART 1 – WRITTEN REPORT (50 points)** from your *Introduction to Data Literacy (CECS 1050)* course.

This rubric is highly structured, blending traditional academic research expectations with technical data analysis skills (Excel and Tableau).

---

## 📊 High-Level Breakdown of Points

The 50 points for the written report are distributed surprisingly evenly across six core areas, meaning you cannot neglect any single section if you want an A.

| Section | Max Points | Percentage of Report | Key Focus Area |
| --- | --- | --- | --- |
| **1.1 Introduction** | 8 pts | 16% | Context, Statistics, SMART Objectives, Questions |
| **1.2 Hypotheses & Model** | 8 pts | 16% | Literature-backed $H_n$, Conceptual Diagram |
| **1.3 Methodology** | 8 pts | 16% | 7-point Likert Scale, $N \ge 120$, Data Cleaning Description |
| **1.4 Results** | 8 pts | 16% | $\ge 5$ Charts + Tableau Dashboard, VIF, Backward Elimination |
| **1.5 Discussion & Conclusion** | 8 pts | 16% | $H_n$ Acceptance/Rejection, $\ge 3$ Recommendations |
| **1.6 Academic Writing** | 10 pts | 20% | Harvard Style ($\ge 10$ sources), 2,000–2,500 words |
| **TOTAL** | **50 pts** | **100%** |  |

---

## 🔍 Critical Analysis: How to Lock In "Excellent" (90–100%)

To maximize your score, you must meet the explicit, quantifiable "tripwires" hidden in the text. If you miss these exact numbers, your grade will automatically drop to a lower tier.

### 1. The Introduction (1.1) & Model (1.2) — *Setting the Stage*

* **The Data Trap:** Do not just write a narrative introduction. To get the full 4 points for the rationale, you *must* include **real statistics and data** to support your background.
* **The Y Variable:** Your research questions and objectives must align perfectly with your dependent variable ($Y$) and the regression model.
* **The Visual Requirement:** For Section 1.2, you must include a visual **conceptual model diagram** showing paths from Independent Variables ($X$) to the Dependent Variable ($Y$), and every single path must be explicitly labeled (e.g., $H_1, H_2, H_3$).

### 2. Methodology (1.3) — *The Survey & Data Rules*

This section is highly prescriptive. If your survey or dataset doesn't match these exact numbers, you lose points immediately:

* **Survey Structure:** 5–7 demographic questions AND 8–10 psychological items.
* **The Scale:** You **must use a 7-point Likert scale** (not 5-point).
* **Sample Size:** You need **at least 120 valid responses**. If you drop below 120 (even to 119), you fall into the "Good" category. If you drop below 80, you fail this subsection.
* **Data Cleaning:** Don't just show the final data. You must explicitly write out a paragraph describing *how* you cleaned the data (e.g., how you handled missing values, removed invalid entries, and numerically coded variables).

### 3. Results (1.4) — *The Technical Core*

This is where your technical data literacy is tested.

* **Visualizations:** You need **at least 5 distinct charts** (mix it up: bar, pie, histogram, scatter plot) **PLUS an interactive Tableau dashboard**. Each one needs a paragraph of interpretation.
* **The Regression Protocol:** Your analysis in Excel cannot just be a basic regression. The rubric outlines a strict step-by-step process:
1. Run a Variance Inflation Factor (**VIF**) check to test for multicollinearity.
2. Execute the **Backward Elimination** method to remove non-significant variables.
3. Fully report $\beta$ coefficients, $p$-values, $R^2$, and Adjusted $R^2$.



### 4. Discussion & Recommendations (1.5) — *The "So What?" Section*

* **Literature Loop:** When you accept or reject your hypotheses based on your $p$-values, you *must* compare your findings back to the academic literature you cited in Section 1.2.
* **Actionable Advice:** You need **at least 3 specific, strategic recommendations**. They must name a specific target audience and be explicitly justified by your regression coefficients (e.g., *"Because Variable X had the highest $\beta$ weight, management should prioritize..."*).

### 5. Academic Quality (1.6) — *Formatting & Scope*

* **Word Count Strictness:** The sweet spot is **2,000 to 2,500 words**. Going under 1,500 or over 3,000 will result in a "Needs Improvement" score (losing up to 4 points).
* **Citations:** You need **at least 10 academic sources** formatted flawlessly in **Harvard style**. Ensure every in-text citation matches the reference list perfectly.

---

## 💡 Strategic Roadmap to an 'A'

If you are writing this paper, execute it in this order to ensure structural harmony:

1. **Define $Y$ first:** Choose a clear, measurable dependent variable suitable for linear regression.
2. **Build the Survey:** Stick exactly to the 5–7 demographic and 8–10 psychological item constraint on a 7-point scale.
3. **Gather & Clean:** Push hard to get 120+ responses, logging your cleaning steps as you go.
4. **Excel First, Tableau Second:** Run your VIF and Backward Elimination in Excel, then port clean data to Tableau to build your dashboard and pull your 5 required charts.
5. **Write with the Rubric Open:** Check off the word count, the 10 Harvard references, and ensure all 5 core sections are present.