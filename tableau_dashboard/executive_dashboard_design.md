# Tableau Executive Dashboard Design

**Project:** Contractor Risk Score Carding System  
**Audience:** C-Suite, VP of Risk Management, Executives  
**Goal:** High-level strategic visibility into the systemic risk exposure of the contractor portfolio.

---

## 🗄️ Data Model
*   **Source Table 1:** `VW_EXEC_PORTFOLIO_RISK` (Snowflake Connection)
*   **Source Table 2:** `VW_EXEC_DEMO_RISK` (Snowflake Connection)
*   *Data Extract Frequency:* Weekly

---

## 📊 View 1: Executive Summary
The "glance-and-go" dashboard for the C-Suite.
*   **BANs (Big A** Numbers):**
    *   Current Total Contracted Workforce (`SUM(CONTRACTOR_COUNT)`)
    *   Overall Portfolio Health Score (Weighted average of all risk bands)
*   **Visual - Stacked Area Chart:** "Portfolio Risk Exposure over Time". 
    *   X-Axis: `SCORE_MONTH`. 
    *   Y-Axis: `PERCENT_OF_PORTFOLIO`. 
    *   Color: `RISK_BAND` (Traffic light colors: Red for High Risk, Green for Excellent).

## 📈 View 2: Portfolio Risk Concentration
Analyzing where the risk lies.
*   **Visual - Treemap:**
    *   Hierarchy: `RISK_BAND` -> `AGE_GROUP`.
    *   Size: `CONTRACTOR_COUNT`.
    *   Color: `AVG_MONTHLY_INCOME`.
    *   *Insight:* Highlights the largest segments of the workforce and visualizes if high risk is concentrated in low-income or specific age brackets.

## 👥 View 3: Demographic Risk Analysis
Understanding the profile of "High Risk" workers.
*   **Visual - Butterfly Chart / Diverging Bar Chart:**
    *   Central Axis: `AGE_GROUP`.
    *   Left side: Count of "Excellent/Good" contractors.
    *   Right side: Count of "Fair/High Risk" contractors.
*   **Visual - Scatter Plot:**
    *   X-Axis: `AVG_MONTHLY_INCOME`.
    *   Y-Axis: Total `CONTRACTOR_COUNT`.
    *   Detail: `AGE_GROUP`.
    *   *Insight:* Correlation between average income tiers and the volume of contractors within those tiers.

---

## 🧮 Calculated Fields (Tableau Format)

**1. Risk Band Color Hex:**
```sql
CASE [RISK_BAND]
    WHEN "Excellent" THEN "#2ca02c" // Green
    WHEN "Good" THEN "#98df8a"      // Light Green
    WHEN "Fair" THEN "#ffbb78"      // Orange
    WHEN "Poor" THEN "#d62728"      // Red
    WHEN "High Risk" THEN "#8c564b" // Dark Red/Brown
END
```

**2. Portfolio Health Index (Calculated KPI):**
```sql
// Assumes Excellent=5, Good=4, Fair=3, Poor=2, High Risk=1
(
  (SUM(IF [RISK_BAND]='Excellent' THEN [CONTRACTOR_COUNT] END) * 5) +
  (SUM(IF [RISK_BAND]='Good' THEN [CONTRACTOR_COUNT] END) * 4) +
  (SUM(IF [RISK_BAND]='Fair' THEN [CONTRACTOR_COUNT] END) * 3) +
  (SUM(IF [RISK_BAND]='Poor' THEN [CONTRACTOR_COUNT] END) * 2) +
  (SUM(IF [RISK_BAND]='High Risk' THEN [CONTRACTOR_COUNT] END) * 1)
) / SUM([CONTRACTOR_COUNT])
```
