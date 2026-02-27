# Alteryx Automated Pipeline Specification

**Project:** Contractor Risk Score Carding System  
**Pipeline Goal:** Automate the end-to-end data ingestion, cleaning, scoring, and database loading process on a weekly schedule.

---

## 🏗️ Workflow Architecture

The Alteryx workflow (`.yxmd`) should be constructed with the following primary macro-blocks:

### 1. Ingestion Layer
*   **Input Data Tool:** Connect to the AWS S3 bucket holding the raw `cs-training.csv` mimicking contractor data.  
    *   *Connection String:* `s3://[YOUR-BUCKET]/data/raw/cs-training.csv`
*   **Select Tool:** Cast data types appropriately. Ensure `SeriousDlqin2yrs` is an Integer, `MonthlyIncome` is Double, and `Age` is an Integer.

### 2. Data Cleaning & Quality Checkpoints
*   **Imputation Tool 1 (Monthly Income):** Replace NULLs in `MonthlyIncome` with the median value calculated via a Summarize tool joined back to the main stream.
*   **Imputation Tool 2 (Dependents):** Replace NULLs in `NumberOfDependents` with `0`.
*   **Message / Test Tool (Quality Check):** Add a gate to STOP processing if the raw row count is empty (0) or missing key columns, preventing empty batch runs from overwriting downstream databases.
*   **Formula Tool (Winsorization):** Manually cap extreme values.
    *   Expression for `DebtRatio`: `IF [DebtRatio] > 3465 THEN 3465 ELSE [DebtRatio] ENDIF`

### 3. Scoring Engine (Integration)
*   **Option A (Python Tool):** Use the Alteryx Python Tool to load the exported `optbinning_process.pkl` and `logistic_model.pkl` from the `models/` directory, apply the WOE transformation, predict probabilities, and scale them to the 300-850 range using the PDO logic.
*   **Option B (Formula Tool):** Use raw IF/THEN statements to manually map the optimal bins to their WOE scores, sum the WOE values multiplied by the logistic regression coefficients, add the intercept, and calculate the Odds and scaled Score.

### 4. Output Layer
*   **Formula Tool:** Add a `PIPELINE_RUN_ID` (using `DateTimeNow()`) and a `SCORE_DATE` column.
*   **Output Data Tool (Snowflake):** Connect to `CONTRACTOR_RISK_DB.ANALYTICS.CONTRACTOR_RISK_SCORES`. 
    *   *Output Options:* Append to Existing.

### 5. Automation
*   Publish the workflow to **Alteryx Server / Gallery**.
*   Schedule to run **Weekly on Sunday at 2:00 AM**.
