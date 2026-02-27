import os
import pandas as pd
import numpy as np
import logging
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from optbinning import BinningProcess
import joblib

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger('ModelTraining')

def load_processed_data(file_path: str) -> pd.DataFrame:
    logger.info(f"Loading cleaned data from {file_path}")
    return pd.read_csv(file_path)

def scale_to_scorecard(probabilities, target_points=600, target_odds=50, pts_to_double_odds=20):
    """
    Scales predicted probabilities to a standard credit score format (e.g., 300 - 850).
    Points to Double the Odds (PDO) logic.
    """
    # Calculate Factor and Offset based on standard scorecard math
    factor = pts_to_double_odds / np.log(2)
    offset = target_points - factor * np.log(target_odds)
    
    # Convert probability of default to odds of good: (1 - p) / p
    # Adding small epsilon to prevent dictating by zero
    p = np.clip(probabilities, 1e-10, 1 - 1e-10)
    odds_good = (1 - p) / p
    
    # Calculate Score
    scores = offset + factor * np.log(odds_good)
    
    # Clip to a realistic 300 - 850 range
    scores = np.clip(np.round(scores), 300, 850)
    return scores

def main():
    processed_path = 'data/processed/cleaned_contractor_data.csv'
    models_dir = 'models'
    os.makedirs(models_dir, exist_ok=True)
    
    df = load_processed_data(processed_path)
    
    # Separate Target and Features
    target_col = 'SeriousDlqin2yrs'
    X = df.drop(columns=[target_col])
    y = df[target_col]
    
    # Train/Test Split
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
    
    logger.info("Initializing Optimal Binning Process (WOE/IV)...")
    feature_names = X.columns.tolist()
    # The BinningProcess calculates WOE and IV for each variable automatically
    binning_process = BinningProcess(variable_names=feature_names)
    
    # Fit the explicit WOE transformations
    binning_process.fit(X_train, y_train)
    
    # Transform to WOE values
    X_train_woe = binning_process.transform(X_train, metric="woe")
    X_test_woe = binning_process.transform(X_test, metric="woe")
    
    logger.info("Training Logistic Regression Model...")
    clf = LogisticRegression(solver='lbfgs', max_iter=1000)
    clf.fit(X_train_woe, y_train)
    
    # Evaluate
    train_preds = clf.predict_proba(X_train_woe)[:, 1]
    test_preds = clf.predict_proba(X_test_woe)[:, 1]
    
    train_auc = roc_auc_score(y_train, train_preds)
    test_auc = roc_auc_score(y_test, test_preds)
    logger.info(f"Train AUC: {train_auc:.4f} | Test AUC: {test_auc:.4f}")
    
    # Scale to Scorecard format
    test_scores = scale_to_scorecard(test_preds)
    
    # Save Model Artifacts
    joblib.dump(binning_process, os.path.join(models_dir, 'optbinning_process.pkl'))
    joblib.dump(clf, os.path.join(models_dir, 'logistic_model.pkl'))
    logger.info("Model and Binning process saved to disk.")
    
    # Save test set with scores for R validation
    validation_df = X_test.copy()
    validation_df['True_Target'] = y_test
    validation_df['Predicted_Prob'] = test_preds
    validation_df['Scaled_Score'] = test_scores
    
    val_out_path = 'data/processed/validation_set_with_scores.csv'
    validation_df.to_csv(val_out_path, index=False)
    logger.info(f"Validation dataset written to {val_out_path} for R and SAS replication steps.")

if __name__ == "__main__":
    main()
