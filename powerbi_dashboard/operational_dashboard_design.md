# Power BI Operational Dashboard Design

**Project:** Contractor Risk Score Carding System  
**Audience:** Operational Risk Managers, Pipeline Engineers  
**Goal:** Track the daily/weekly health of the scoring pipeline and perform granular review of individual contractor scores.

---

## 🗄️ Data Model
*   **Fact Table:** `VW_OP_DASH_SUMMARY` (Direct Query to Snowflake)
*   **Fact Table:** `VW_OP_DASH_DATA_QUALITY` (Direct Query to Snowflake)

---

## 📊 View 1: Operational Overview
A high-level view of the current batch of scored contractors.
*   **KPI Cards:**
    *   Total Contractors Scored: `COUNT(VW_OP_DASH_SUMMARY[CONTRACTOR_ID])`
    *   Average Portfolio Score: `AVERAGE(VW_OP_DASH_SUMMARY[MODEL_SCORE])`
    *   % High Risk: `DIVIDE(CALCULATE(COUNTROWS(VW_OP_DASH_SUMMARY), VW_OP_DASH_SUMMARY[RISK_BAND] = "High Risk"), COUNTROWS(VW_OP_DASH_SUMMARY))`
*   **Visual - Map/Geo (Optional):** If ZIP codes are added, display density of High Risk contractors.
*   **Filters:** Score Date, Risk Band.

## 📈 View 2: Score Distribution
Deep dive into the statistical spread of the credit scores.
*   **Visual - Histogram:** X-Axis: `MODEL_SCORE` (binned by 10s or 20s). Y-Axis: Count of Contractors.
    *   *Conditional Formatting:* Red for scores < 550, Yellow 550s-650, Green 650+.
*   **Visual - Box Plot (Custom Visual):** Showing interquartile ranges of scores across different `Age Groups` or `Income Brackets`.

## 🔍 View 3: Individual Contractor Drill-down
Detailed table view for risk analysts to review specific contractors.
*   **Visual - Matrix / Table:**
    *   Columns: ID, Output Score, Risk Band, Predicted Prob, Age, Monthly Income, Debt Ratio.
    *   *Feature:* Enable drill-through passing the `CONTRACTOR_ID` to see historical scoring trends for that specific individual (if history is maintained).

## ⚙️ View 4: Pipeline Data Quality & Drift Drift
Monitor the ML ops health of the system.
*   **Visual - Line Chart (Trend):** X-Axis: `SCORE_DATE`. Y-Axis: Average Score, Min Score, Max Score. 
    *   *Goal:* Ensure the score distribution is not drifting dramatically over time.
*   **Visual - Line Chart (Missing Data):** Trend of `MISSING_SCORES_COUNT` over time from `VW_OP_DASH_DATA_QUALITY`. 
    *   *Goal:* Catch ingestion errors early.

---

## 🧮 Recommended DAX Measures

```DAX
-- Calculate % of Portfolio in High Risk Band
Pct_High_Risk = 
VAR Total_Count = COUNTROWS('VW_OP_DASH_SUMMARY')
VAR High_Risk_Count = CALCULATE(COUNTROWS('VW_OP_DASH_SUMMARY'), 'VW_OP_DASH_SUMMARY'[RISK_BAND] = "High Risk")
RETURN DIVIDE(High_Risk_Count, Total_Count, 0)

-- Flag extreme debt ratio manually
Is_Extreme_Debt = IF(AVERAGE('VW_OP_DASH_SUMMARY'[DEBT_RATIO]) > 2.0, "Flagged", "Normal")
```
