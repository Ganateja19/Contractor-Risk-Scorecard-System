import os
import pandas as pd
import numpy as np
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger('DataPrep')

def load_data(file_path: str) -> pd.DataFrame:
    """Loads raw contractor data. Creates a dummy dataset if the Kaggle file is missing."""
    if not os.path.exists(file_path):
        logger.warning(f"{file_path} not found. Generating a synthetic dataset for demonstration purposes.")
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        # Synthetic data generation mimicking 'Give Me Some Credit'
        np.random.seed(42)
        n_samples = 1000
        df_dummy = pd.DataFrame({
            'Unnamed: 0': range(1, n_samples + 1),
            'SeriousDlqin2yrs': np.random.choice([0, 1], size=n_samples, p=[0.93, 0.07]),
            'RevolvingUtilizationOfUnsecuredLines': np.random.lognormal(mean=0, sigma=0.5, size=n_samples),
            'age': np.random.normal(loc=52, scale=14, size=n_samples).astype(int),
            'NumberOfTime30-59DaysPastDueNotWorse': np.random.poisson(lam=0.4, size=n_samples),
            'DebtRatio': np.random.lognormal(mean=3, sigma=1, size=n_samples),
            'MonthlyIncome': np.random.normal(loc=6500, scale=3000, size=n_samples),
            'NumberOfOpenCreditLinesAndLoans': np.random.poisson(lam=8, size=n_samples),
            'NumberOfTimes90DaysLate': np.random.poisson(lam=0.2, size=n_samples),
            'NumberRealEstateLoansOrLines': np.random.poisson(lam=1, size=n_samples),
            'NumberOfTime60-89DaysPastDueNotWorse': np.random.poisson(lam=0.2, size=n_samples),
            'NumberOfDependents': np.random.poisson(lam=0.7, size=n_samples)
        })
        # Introduce some missing values to mirror reality
        df_dummy.loc[np.random.choice(df_dummy.index, 200), 'MonthlyIncome'] = np.nan
        df_dummy.loc[np.random.choice(df_dummy.index, 50), 'NumberOfDependents'] = np.nan
        
        df_dummy.to_csv(file_path, index=False)
        return df_dummy
    
    logger.info(f"Loading data from {file_path}")
    return pd.read_csv(file_path)

def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    """Imputes missing values and handles extreme outliers."""
    logger.info("Starting data cleaning...")
    
    # 1. Drop the arbitrary ID column from Kaggle if it exists
    if 'Unnamed: 0' in df.columns:
        df = df.drop(columns=['Unnamed: 0'])
    
    # 2. Handle Missing Values
    # Impute MonthlyIncome with median
    if 'MonthlyIncome' in df.columns:
        median_income = df['MonthlyIncome'].median()
        df['MonthlyIncome'] = df['MonthlyIncome'].fillna(median_income)
        logger.info(f"Imputed missing MonthlyIncome with median: {median_income}")
    
    # Impute NumberOfDependents with 0
    if 'NumberOfDependents' in df.columns:
        df['NumberOfDependents'] = df['NumberOfDependents'].fillna(0)
        logger.info("Imputed missing NumberOfDependents with 0")
        
    # 3. Handle Extreme Outliers (Winsorize 99th percentile for certain variables)
    cols_to_winsorize = ['RevolvingUtilizationOfUnsecuredLines', 'DebtRatio']
    for col in cols_to_winsorize:
        if col in df.columns:
            p99 = df[col].quantile(0.99)
            df[col] = np.where(df[col] > p99, p99, df[col])
            logger.info(f"Winsorized {col} at 99th percentile: {p99:.2f}")

    return df

def main():
    raw_data_path = 'data/raw/cs-training.csv'
    processed_dir = 'data/processed'
    os.makedirs(processed_dir, exist_ok=True)
    
    # Load
    df = load_data(raw_data_path)
    
    # Clean
    cleaned_df = clean_data(df)
    
    # Save
    out_path = os.path.join(processed_dir, 'cleaned_contractor_data.csv')
    cleaned_df.to_csv(out_path, index=False)
    logger.info(f"Cleaned dataset saved to {out_path}")

if __name__ == "__main__":
    main()
