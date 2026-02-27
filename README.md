<div align="center">
  <h1>🏗️ Contractor Risk Scorecard System</h1>
  <h3>An End-to-End Enterprise Predictive Analytics Workflow</h3>
</div>

<p align="center">
  <b>A comprehensive data science portfolio project simulating a real-world banking credit risk lifecycle. Built with Python, Snowflake, AWS, SAS, R, and Business Intelligence (BI) Dashboard specifications to evaluate the financial health of independent contractors.</b>
</p>

---

## 🎯 The Business Problem
Engaging with independent contractors introduces inherent financial and operational risks if they experience sudden insolvency. Traditional heuristic checks are manual, slow, and lack predictive power.

**Our Objective:** Automate contractor risk assessment by ingesting historical financial profiles, engineering predictive features (WOE/IV), training a logistical probability model, and scaling the output to a normalized **300 to 850** scorecard index—distributing actionable intelligence to operational teams via Data Warehousing and localized BI reporting tools.

## 🛠️ The Enterprise Tech Stack
This project intentionally mirrors a robust, production-grade enterprise environment across the entire pipeline:

*   **Data Lake / Ingestion:** `AWS S3`, `Boto3`
*   **Data Warehousing:** `Snowflake SQL` (Views & Schema definition)
*   **Predictive Modeling (Core):** `Python` (`scikit-learn`, `optbinning`, `pandas`)
*   **Automated Pipeline (ETL):** `Alteryx` Architecture Specification
*   **Validation & Regulatory Replication:** `R` (`pROC`), `SAS` (`PROC LOGISTIC`)
*   **Actionable Intelligence:** `Power BI` (Operational Dashboards), `Tableau` (Executive Overview)

---

## 📊 Pipeline Architecture & Methodology

### 1. Data Engineering & Ingestion ☁️
Raw data (modeled after Kaggle's *Give Me Some Credit* dataset) is systematically ingested into an **AWS S3** bucket. Python scripts handle null imputation (e.g., matching missing income to medians) and winsorize extreme outliers in Debt Ratios at the 99th percentile to stabilize the model.

### 2. Algorithmic Scorecard Development 🧠
The core of the system relies on predictive statistical algorithms:
*   **Weight of Evidence (WOE) & Information Value (IV):** Calculates optimal monotonic bins for continuous variables (Age, Utilization lines) to assess exact predictive strength.
*   **Logistic Regression:** Trained on the WOE values to output a raw Probability of Default (PD).
*   **PDO Scorecard Scaling:** The logarithmic odds are mathematically bounded and scaled using the Points-to-Double Odds (PDO) method, returning an intuitive **300 - 850 credit score**.

### 3. Cross-Language Validation (Governance) ⚖️
To meet strict financial compliance standards (e.g., Basel III inspired governance):
*   **SAS Replication:** The exact algorithm is rewritten using SAS Enterprise Miner logic to prove that the open-source Python model can be rebuilt in high-security legacy banking systems.
*   **R Validation:** The Python predictions are independently assessed in R, plotting diagnostic ROC curves and evaluating the Gini coefficient.

### 4. Democratizing the Data 📈
The scaled scores and raw data write via Alteryx integration to **Snowflake**, where comprehensive SQL views feed high-level Dashboards:
*   **Power BI:** Built for risk engineers to monitor daily pipeline Data Drift, missing score rates, and individual contractor lookups.
*   **Tableau:** Designed for the C-Suite, providing macroscopic Treemaps and Stacked Area charts visualizing portfolio risk concentration across income and age demographics.

---

## 🚀 Execution & Results

### The Output
*Based on a simulated 1,000 contractor validation set:*
The optimal binning and logistic regression successfully converged, identifying **Historical Utilization Lines** and **Age** as primary drivers of default.

```text
--- Normalized Scorecard Output Sample ---
Contractors hold an average score of 577, with a Standard Deviation of 31 points.

    Actual Default (2Yrs)  |  Probability(Default) |  Scaled Score (300-850)
               No          |          6.0%         |         566
               No          |          7.8%         |         558
               Yes         |         23.2%         |         522  <-- High Risk
               No          |          0.6%         |         632  <-- Low Risk
               No          |          5.1%         |         571
```

### Running the System Locally

1. **Clone the repository and instantiate virtual environment:**
    ```bash
    git clone https://github.com/yourusername/contractor-risk-scorecard.git
    cd contractor-risk-scorecard
    pip install pandas scikit-learn optbinning boto3 snowflake-connector-python
    ```
2. **Execute the Python Modeling core:**
    *The pipeline will automatically generate a modeled synthetic dataset if the original Kaggle CS-Training file is not mounted in `data/raw/`.*
    ```bash
    python python_modeling/01_data_prep.py
    python python_modeling/02_model_training.py
    ```
3. **Run Validation (Requires R):**
    ```bash
    Rscript r_validation/model_validation.R
    ```
4. **Deploy DDL (Optional):**
    Push `sql_snowflake/01_ddl_setup.sql` to your designated Snowflake environment.

## 🗂️ Project Directory
```text
contractor-risk-scorecard/
├── README.md                              
├── aws_s3/                                # Data Lake Ingestion
│   └── s3_data_sync.py
├── sql_snowflake/                         # Warehouse Views
│   └── 01_ddl_setup.sql
├── python_modeling/                       # PD Model & Scaling
│   ├── 01_data_prep.py
│   └── 02_model_training.py
├── sas_replication/                       # Governance 
│   └── scorecard_replication.sas
├── r_validation/                          # Analytics 
│   └── model_validation.R
├── alteryx_pipeline/                      # ETL Specs
│   └── pipeline_specification.md
└── [powerbi/tableau]_dashboard/           # Visualization Specs
    └── dashboard_design.md
```

---
*Developed by Manasa G.*
