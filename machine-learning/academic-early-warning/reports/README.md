# Reports

These artifacts are generated directly by executing `../03_MiniProject_Nour.ipynb` from top to bottom on the validated 4,424-row dataset (`random_state=42`, stratified 80/20 split):

## Tabular and JSON Outputs
- `model_results.csv`: test-set metrics (Accuracy, Precision, Recall, F1, ROC-AUC) and confusion-matrix counts (`TN, FP, FN, TP`) for all six models.
- `model_results_bootstrap_ci.csv`: 95% bootstrap confidence intervals (1,000 resamples) for Precision, Recall, and F1.
- `best_model_paired_differences.csv`: paired bootstrap comparisons of Logistic Regression (highest recall) against each other classifier.
- `sensitivity_without_financial_status.csv`: supplementary test-set metrics after excluding `Debtor` and `Tuition fees up to date`.
- `fairness_subgroup_metrics.csv`: subgroup Recall, Precision, FPR, FNR, F1, and confusion counts for Logistic Regression and RBF SVM across Gender, Age at enrollment, Marital status, Nacionality, and Educational special needs.
- `fairness_disparity_summary.csv`: per-attribute Max–Min subgroup disparity gaps across Recall, Precision, FPR, FNR, and flagged rate.
- `threshold_sweep_metrics.csv`: native decision-threshold sweeps for Logistic Regression (`predict_proba`) and RBF SVM (`decision_function`) mapping thresholds to flagged share, dropouts caught, missed dropouts, and false alarms.
- `advisor_capacity_operating_points.csv`: head-to-head comparison of Logistic Regression and RBF SVM at fixed advisor outreach capacity budgets (Top 10% through Top 50% flagged share plus default thresholds).
- `model_hyperparameters.json`: exact classifier hyperparameters, split configuration, and preprocessing pipeline specification.
- `classification_reports.txt` and `classification_reports.json`: per-class (`Not Dropout` and `Dropout`) precision, recall, F1, macro, and weighted averages for all six models.
- `run_info.json`: Python and library versions, dataset/split sizes, seed, and highest-recall classifier.

## Figures
- `fig_01_original_outcome_distribution.png`: original three-class outcome counts (`Graduate`, `Dropout`, `Enrolled`).
- `fig_02_model_metric_comparison.png`: grouped bar chart of test-set metrics across all six models.
- `fig_03_confusion_matrices.png`: confusion matrices for all six models on the shared 885-student test set.
- `fig_04_roc_curves.png`: ROC curves and AUC scores for all six models.
- `fig_05_fairness_subgroup_error_rates.png`: subgroup Recall, Precision, FPR, and FNR comparison for Logistic Regression and RBF SVM across demographic groups.
- `fig_06_precision_recall_and_threshold_curves.png`: Precision–Recall curves, native threshold sweeps, and advisor outreach capacity tradeoff curves.

## Audit Summary
- `AUDIT_AND_EVALUATION_SUMMARY.md`: full verification audit, exact hyperparameters, discrepancy resolution (including Random Forest FP = 96 vs. 150), subgroup fairness audit, outreach threshold calibration, feature-timing caveats, and pre-Canva review checklist.
