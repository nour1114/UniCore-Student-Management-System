# Academic Early Warning Classification

Mini-project for the ML Session 03 requirements (verified end-to-end).

## Objective
Predict `Dropout` vs `Not Dropout` using enrollment-related student records so academic advisors can offer timely, human-reviewed support. The positive class is `Dropout` (`1`); `Not Dropout` (`0`) combines `Enrolled` and `Graduate`.

## Dataset
UCI Machine Learning Repository, *Predict Students' Dropout and Academic Success* (ID 697), DOI: https://doi.org/10.24432/C5MC89, License: CC BY 4.0.

The included `data.csv` is converted from the original semicolon-delimited file to standard comma-separated CSV (4,424 rows, 37 columns = 36 features + `Target`, 0 missing values, 0 exact duplicate rows; `Graduate`: 2,209, `Dropout`: 1,421, `Enrolled`: 794). Original target labels are retained and binarized inside the notebook. One source column header contains a trailing tab (`Daytime/evening attendance\t`); the notebook strips column-name whitespace and auto-detects comma vs. semicolon delimiters. A backup of the original pre-audit dataset and report files is preserved in `backups/original/`.

## Project structure
```text
03_MiniProject_Nour.ipynb   executed notebook (outputs included)
data.csv                    repaired & validated dataset (4,424 x 37)
requirements.txt            Python dependencies
backups/original/           pre-audit backup of original data.csv and reports/
reports/
  AUDIT_AND_EVALUATION_SUMMARY.md           full verification audit & pre-Canva checklist
  model_results.csv                         test-set metrics + confusion counts (TN, FP, FN, TP)
  model_results_bootstrap_ci.csv            95% bootstrap intervals (1,000 resamples)
  best_model_paired_differences.csv         paired bootstrap differences vs. Logistic Regression
  sensitivity_without_financial_status.csv  robustness check without financial-status fields
  fairness_subgroup_metrics.csv             subgroup Recall, Precision, FPR, FNR (LR & RBF SVM)
  fairness_disparity_summary.csv            Max-Min subgroup disparity summary by attribute
  threshold_sweep_metrics.csv               decision-threshold sweep for LR & RBF SVM
  advisor_capacity_operating_points.csv     head-to-head LR vs SVM at 10%-50% outreach capacity
  model_hyperparameters.json                exact classifier hyperparameters & pipeline spec
  classification_reports.txt / .json        per-class classification reports for all six models
  run_info.json                             Python/library versions, split sizes, seed
  fig_01_original_outcome_distribution.png  original three-class outcome distribution
  fig_02_model_metric_comparison.png        grouped test-set metric comparison
  fig_03_confusion_matrices.png             all six confusion matrices on the shared test set
  fig_04_roc_curves.png                     ROC curves and AUC scores
  fig_05_fairness_subgroup_error_rates.png  subgroup fairness error-rate comparison
  fig_06_precision_recall_and_threshold_curves.png  PR curves, threshold sweeps & advisor capacity
```

## Important methodology
- Excludes all 12 first- and second-semester curricular-unit performance columns, leaving 24 retained predictors (17 categorical, 7 numerical). No GPA thresholds are used.
- The timing of `Debtor` and `Tuition fees up to date` is uncertain. Both fields are retained in the main 24-feature comparison and evaluated separately in a 22-feature sensitivity check without them. Do not describe the full feature set as strictly available at initial enrollment unless the institution confirms this timing.
- Integer-coded categorical features (e.g., course, application mode, parents' qualification/occupation, marital status, nationality) are one-hot encoded rather than treated as continuous numbers.
- Uses one stratified 80/20 train/test split (`random_state=42`) shared by all six models (3,539 train / 885 test; 601 `Not Dropout` and 284 `Dropout` in the test set).
- Numerical preprocessing (`SimpleImputer(strategy="median")` + `StandardScaler`) and categorical preprocessing (`SimpleImputer(strategy="most_frequent")` + `OneHotEncoder(handle_unknown="ignore")`) live inside scikit-learn `Pipeline`/`ColumnTransformer` objects fitted on training data only.
- Evaluates six models with fixed baseline hyperparameters (no tuning on the test set):
  - **Dummy (most frequent):** `DummyClassifier(strategy="most_frequent")`
  - **Logistic Regression:** `LogisticRegression(max_iter=2000, class_weight="balanced", random_state=42)`
  - **K-Nearest Neighbors:** `KNeighborsClassifier(n_neighbors=7, weights="distance")`
  - **Decision Tree:** `DecisionTreeClassifier(max_depth=8, min_samples_split=10, class_weight="balanced", random_state=42)`
  - **Random Forest:** `RandomForestClassifier(n_estimators=300, max_depth=None, min_samples_leaf=2, class_weight="balanced", random_state=42, n_jobs=-1)`
  - **Support Vector Machine (RBF):** `SVC(kernel="rbf", C=1.0, class_weight="balanced", random_state=42)` (ROC-AUC from `decision_function`)
- Prioritizes Dropout Recall while weighing precision, F1, false negatives, false positives, and advisor outreach capacity.

## Verified results (test set, positive class = Dropout)
Produced directly by executing `03_MiniProject_Nour.ipynb` and saved in `reports/model_results.csv` (sorted by Recall, then F1). Confusion matrix order: `TN, FP, FN, TP`.

| Model | Accuracy | Precision | Recall | F1 | ROC-AUC | TN | FP | FN | TP |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Logistic Regression | 0.758 | 0.604 | **0.718** | 0.656 | 0.836 | 467 | 134 | **80** | **204** |
| Support Vector Machine | 0.783 | 0.650 | 0.701 | **0.675** | **0.836** | 494 | 107 | 85 | 199 |
| Random Forest | **0.786** | 0.666 | 0.673 | 0.669 | 0.835 | 505 | **96** | 93 | 191 |
| Decision Tree | 0.749 | 0.601 | 0.651 | 0.625 | 0.758 | 478 | 123 | 99 | 185 |
| K-Nearest Neighbors | 0.745 | **0.693** | 0.366 | 0.479 | 0.725 | 555 | 46 | 180 | 104 |
| Dummy (most frequent) | 0.679 | 0.000 | 0.000 | 0.000 | 0.500 | 601 | 0 | 284 | 0 |

### Final Recommendation

Based on the evaluation results, **Logistic Regression is the recommended model** because it achieved the highest Dropout Recall of 0.718, identifying 204 out of 284 students who eventually dropped out. This makes it suitable for the project's early-warning objective, where missing a student who may drop out (False Negative) is considered more costly than incorrectly flagging a student (False Positive). However, its Precision of 0.604 means that some flagged students will not belong to the actual Dropout class. SVM achieved the highest F1-score of 0.675, while Random Forest achieved the highest Accuracy of 0.786, making both reasonable alternatives depending on the evaluation priority. Logistic Regression was selected because Recall is the main priority of this project, and it also offers a relatively interpretable classification approach. The model should be used as a decision-support tool to help academic advisors identify students who may need additional support, rather than making decisions automatically. Finally, the results should be interpreted with caution because the dataset represents students from a single higher-education institution.

See `reports/AUDIT_AND_EVALUATION_SUMMARY.md` for bootstrap confidence intervals (`reports/best_model_paired_differences.csv`), subgroup fairness audit findings (`reports/fairness_subgroup_metrics.csv`), and outreach threshold calibration (`reports/advisor_capacity_operating_points.csv`).

## Run
```bash
pip install -r requirements.txt
jupyter notebook 03_MiniProject_Nour.ipynb
```
Then use *Kernel → Restart & Run All*.

Headless alternative:
```bash
jupyter nbconvert --to notebook --execute 03_MiniProject_Nour.ipynb --inplace
```

## Limitations
- Educational prototype based on one Portuguese higher-education institution, evaluated with a single random split and no external or later-cohort validation. It is not validated for student-level decisions and should only support human-reviewed outreach.
- Removing `Debtor` and `Tuition fees up to date` lowers ROC-AUC (Logistic Regression 0.836 to 0.785; SVM 0.836 to 0.781; Random Forest 0.835 to 0.773) and precision (~0.52 to 0.54), while recall remains around 0.71 to 0.72 for SVM and Logistic Regression. Confirm field availability before any enrollment-time deployment.
- Models use fixed baseline hyperparameters; default thresholds flag 35%–38% of students. See `reports/advisor_capacity_operating_points.csv` and `reports/fig_06_precision_recall_and_threshold_curves.png` for calibrated operating points matched to advisor outreach capacity.
- Several features describe personal characteristics (gender, age, nationality, marital status, special needs). The subgroup fairness audit (`reports/fairness_subgroup_metrics.csv`, `reports/fig_05_fairness_subgroup_error_rates.png`) found substantial age and gender error-rate disparities and small test samples for Non-Portuguese (`n = 26`) and Educational special needs (`n = 10`) that must be monitored before any pilot.
- The system should support human-reviewed outreach, never automatic labels or high-stakes decisions about students.

## Attribution
UCI Machine Learning Repository: *Predict Students' Dropout and Academic Success*, ID 697.  
DOI: https://doi.org/10.24432/C5MC89  
License: CC BY 4.0.
