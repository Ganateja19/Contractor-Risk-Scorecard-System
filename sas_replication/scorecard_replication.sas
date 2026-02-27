/******************************************************************************
* PROJECT: Contractor Risk Score Carding System
* SCRIPT: scorecard_replication.sas
* PURPOSE: Replicate Python's logistic regression and WOE methodology in a 
*          simulated Enterprise SAS environment (common in regulatory banking).
* AUTHOR: Associate Data Scientist
******************************************************************************/

/* 1. Define Library mapping to the processed data directory */
LIBNAME riskdata '/path/to/data/processed';

/* 2. Import Data (For demonstration, reading the cleaned output from Python) */
PROC IMPORT DATAFILE="/path/to/data/processed/cleaned_contractor_data.csv"
    OUT=riskdata.contractor_raw
    DBMS=CSV
    REPLACE;
    GETNAMES=YES;
RUN;

/* 3. Handle Extreme Outliers (Winsorize 99th Pctl similarly to Python) */
PROC UNIVARIATE DATA=riskdata.contractor_raw NOPRINT;
    VAR RevolvingUtilizationOfUnsecuredLines DebtRatio;
    OUTPUT OUT=pctl P99=ru_p99 dr_p99;
RUN;

DATA riskdata.contractor_clean;
    SET riskdata.contractor_raw;
    IF _N_ = 1 THEN SET pctl;
    
    IF RevolvingUtilizationOfUnsecuredLines > ru_p99 THEN RevolvingUtilizationOfUnsecuredLines = ru_p99;
    IF DebtRatio > dr_p99 THEN DebtRatio = dr_p99;
RUN;

/* 4. WOE Binning using SAS Enterprise Miner tools (simulated via PROC HPBIN) */
/* Requires SAS High-Performance Data Mining */
PROC HPBIN DATA=riskdata.contractor_clean NUMBIN=10 WOE;
    TARGET SeriousDlqin2yrs / LEVEL=BINARY;
    INPUT Age MonthlyIncome DebtRatio RevolvingUtilizationOfUnsecuredLines / LEVEL=INTERVAL;
    ODS OUTPUT WOE=woe_table;
    OUTPUT OUT=riskdata.contractor_binned;
RUN;

/* 5. Logistic Regression Scorecard Modeling */
PROC LOGISTIC DATA=riskdata.contractor_binned DESCENDING OUTMODEL=riskdata.scorecard_model;
    MODEL SeriousDlqin2yrs = 
        BIN_Age 
        BIN_MonthlyIncome 
        BIN_DebtRatio 
        BIN_RevolvingUtilizationOfUnsecuredLines;
    
    /* Output predicted probabilities for validation */
    OUTPUT OUT=riskdata.scored_contractors P=PredProb;
RUN;

/* 6. Score Scaling Macros (Points to Double Odds) */
%LET TargetScore = 600;
%LET TargetOdds = 50;
%LET PDO = 20;
%LET Factor = %SYSEVALF(&PDO / %SYSFUNC(LOG(2)));
%LET Offset = %SYSEVALF(&TargetScore - &Factor * %SYSFUNC(LOG(&TargetOdds)));

DATA riskdata.final_scorecard;
    SET riskdata.scored_contractors;
    
    /* Convert Probability to Odds */
    OddsGood = (1 - PredProb) / MAX(PredProb, 0.00000001);
    
    /* Scale to Score */
    PdoScore = ROUND(&Offset + &Factor * LOG(OddsGood));
    
    /* Enforce Bounds (300 to 850) */
    IF PdoScore > 850 THEN FinalScore = 850;
    ELSE IF PdoScore < 300 THEN FinalScore = 300;
    ELSE FinalScore = PdoScore;
RUN;

/* 7. Export results to validate against Python */
PROC EXPORT DATA=riskdata.final_scorecard
    OUTFILE="/path/to/data/processed/sas_validation_set_with_scores.csv"
    DBMS=CSV
    REPLACE;
RUN;
