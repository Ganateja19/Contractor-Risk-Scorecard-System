# ==============================================================================
# PROJECT: Contractor Risk Score Carding System
# SCRIPT: model_validation.R
# PURPOSE: Independent validation of the Python Logistic Scorecard predictions 
#          to assess regulatory robustness, calculating ROC, AUC, and Gini.
# ==============================================================================

# Install required packages if not present
if (!require("pROC")) install.packages("pROC", dependencies = TRUE)
if (!require("InformationValue")) install.packages("InformationValue", dependencies = TRUE)
if (!require("ggplot2")) install.packages("ggplot2", dependencies = TRUE)

library(pROC)
library(InformationValue)
library(ggplot2)

# Set base path (Assumes script is run from project root directory)
data_path <- "data/processed/validation_set_with_scores.csv"

# Ensure the validation file exists (Output from Python pipeline)
if (!file.exists(data_path)) {
  stop(paste("Validation data not found at", data_path, "\nPlease run Python modeling steps first."))
}

# Load the validation dataset
cat("Loading Data from:", data_path, "\n")
val_data <- read.csv(data_path)

# Extract True Labels and Predicted Probabilities
actuals <- val_data$True_Target
predicted_probs <- val_data$Predicted_Prob
scaled_scores <- val_data$Scaled_Score

# ==============================================================================
# Evaluation Metrics
# ==============================================================================

cat("\nCalculating Validation Metrics...\n")
cat("---------------------------------\n")

# 1. Optimal Cutoff for Accuracy Validation
opt_cutoff <- optimalCutoff(actuals, predicted_probs)[1]
cat("Optimal Probability Cutoff:", round(opt_cutoff, 4), "\n")

# 2. AUC (Area Under the Curve)
roc_obj <- roc(actuals, predicted_probs, quiet = TRUE)
auc_val <- auc(roc_obj)
cat("AUC (Area Under Curve):", round(auc_val, 4), "\n")

# 3. Gini Coefficient
# Gini = 2 * AUC - 1
gini_val <- 2 * auc_val - 1
cat("Gini Coefficient:", round(gini_val, 4), "\n")

# 4. Kolmogorov-Smirnov (KS) Statistic
ks_stat <- ks_stat(actuals, predicted_probs)
cat("KS Statistic:", round(ks_stat, 4), "\n")

# ==============================================================================
# Visualization
# ==============================================================================
cat("\nGenerating ROC Curve Plot...\n")

dir.create("R_Validation_Plots", showWarnings = FALSE)

# Generate ROC Curve using ggplot built-ins in pROC
png("r_validation/roc_curve_validation.png", width=800, height=600, res=150)
plot(roc_obj, col="blue", lwd=2, main=paste("ROC Curve - Validation (AUC:", round(auc_val, 3), ")"))
dev.off()

# Score Distribution Plot
png("r_validation/score_distribution.png", width=800, height=600, res=150)
hist(scaled_scores, breaks=50, col="skyblue", border="white", 
     main="Distribution of Scaled Risk Scores (300 - 850)", 
     xlab="Risk Score", ylab="Frequency")
dev.off()

cat("Validation complete! Plots saved to the 'r_validation' directory.\n")
