import pandas as pd
df = pd.read_csv('data/processed/validation_set_with_scores.csv')
with open('output_summary.txt', 'w') as f:
    f.write(f"Total Validated Contractors: {len(df)}\n")
    f.write(f"Average Scaled Score: {df['Scaled_Score'].mean():.2f}\n\n")
    f.write("--- Score Distribution ---\n")
    f.write(str(df['Scaled_Score'].describe()) + "\n\n")
    f.write("--- Pipeline Output Sample (Top 5 rows) ---\n")
    f.write(df[['True_Target', 'Predicted_Prob', 'Scaled_Score', 'DebtRatio', 'MonthlyIncome']].head(5).to_string())
