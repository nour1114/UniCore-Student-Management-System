# Academic Early Warning — Final Audit and Evaluation Summary

**Module:** `machine-learning/academic-early-warning/`  
**Primary Notebook:** `03_MiniProject_Nour.ipynb`  
**Audit Date:** 2026-12-14  
**Status:** Verified end-to-end; all reported numbers come directly from the live executed notebook and saved artifacts in `reports/`.

---

## 1. Executive Summary

- **Backup preserved:** Original `data.csv` and original `reports/*` files were copied to `backups/original/` with SHA-256 checksums (`backups/original/SHA256SUMS.txt`) before any edits.
- **Dataset repaired and validated:** Four missing newline characters in `data.csv` (lines 1000, 1999, 2998, and 3997) were restored without dropping, duplicating, or inventing any data. Byte-level verification confirmed that the only change is the four inserted `\n` bytes. The validated dataset contains **4,424 student records across 37 columns**, 0 missing values, and 0 exact duplicates (`Graduate`: 2,209; `Dropout`: 1,421; `Enrolled`: 794).
- **Notebook executed end-to-end:** `03_MiniProject_Nour.ipynb` ran cleanly from top to bottom under Python 3.12.12, pandas 3.1.2, numpy 2.5.5, scikit-learn 1.10.0, and matplotlib 3.11.2. Every metric across all six models, bootstrap confidence intervals, paired bootstrap comparisons, and sensitivity checks reproduced identically to six decimal places.
- **Random Forest false-positive discrepancy resolved:** The external statistical report (`Statistical_Comparison_LR_vs_RF_Final_1797288312540.docx`, Section 2) listed Random Forest `FP = 150` in its six-model table. Live execution confirms full-feature Random Forest has **`FP = 96`** (`TN = 505, FP = 96, FN = 93, TP = 191`). The value `150` was mistakenly copied from the sensitivity run excluding financial-status fields (`sensitivity_without_financial_status.csv`, where Random Forest has `TN = 451, FP = 150, FN = 106, TP = 178`).
- **Scope aligned:** The obsolete `machine-learning/tuition-payment-prediction/` scaffold and all repository references to Tuition Payment Prediction were removed. The GPA Prediction module (`machine-learning/gpa-prediction/`) remains separate and untouched.

---

## 2. Dataset, Split, and Preprocessing Verification

- **Source:** UCI Machine Learning Repository, *Predict Students' Dropout and Academic Success* (ID 697), DOI: `10.24432/C5MC89`, License: CC BY 4.0.
- **Target encoding:** Binary classification with `Dropout = 1` (positive class, 1,421 records / 32.1%) and `Not Dropout = 0` (`Enrolled` + `Graduate`, 3,003 records / 67.9%). No synthetic GPA threshold is used.
- **Feature exclusions:** All 12 first- and second-semester curricular-unit performance columns are excluded prior to modeling, leaving **24 predictors**:
  - **7 numerical features:** `Application order`, `Previous qualification (grade)`, `Admission grade`, `Age at enrollment`, `Unemployment rate`, `Inflation rate`, `GDP`.
  - **17 categorical features:** `Marital status`, `Application mode`, `Course`, `Daytime/evening attendance` (trailing tab stripped), `Previous qualification`, `Nacionality`, `Mother's qualification`, `Father's qualification`, `Mother's occupation`, `Father's occupation`, `Displaced`, `Educational special needs`, `Debtor`, `Tuition fees up to date`, `Gender`, `Scholarship holder`, `International`.
- **Train/test split:** Single stratified 80/20 split (`random_state = 42`) shared by all six models:
  - Training set: **3,539** students (Dropout rate: 32.13%)
  - Test set: **885** students (**601 Not Dropout**, **284 Dropout**; Dropout rate: 32.09%)
  - Zero index overlap verified by assertion.
- **Leakage-free preprocessing:** Each classifier is wrapped in a `sklearn.pipeline.Pipeline` with its own cloned `ColumnTransformer` fitted on `X_train` only:
  - Numerical: `SimpleImputer(strategy="median")` → `StandardScaler()`
  - Categorical: `SimpleImputer(strategy="most_frequent")` → `OneHotEncoder(handle_unknown="ignore")`

---

## 3. Exact Model Hyperparameters

Recorded directly from `03_MiniProject_Nour.ipynb` and exported to `reports/model_hyperparameters.json`. Hyperparameters were fixed in advance; no test-set tuning was performed.

| Model | Estimator Class | Configured Hyperparameters |
|---|---|---|
| Dummy (most frequent) | `DummyClassifier` | `strategy="most_frequent"` |
| Logistic Regression | `LogisticRegression` | `max_iter=2000`, `class_weight="balanced"`, `random_state=42` |
| K-Nearest Neighbors | `KNeighborsClassifier` | `n_neighbors=7`, `weights="distance"` |
| Decision Tree | `DecisionTreeClassifier` | `max_depth=8`, `min_samples_split=10`, `class_weight="balanced"`, `random_state=42` |
| Random Forest | `RandomForestClassifier` | `n_estimators=300`, `max_depth=None`, `min_samples_leaf=2`, `class_weight="balanced"`, `random_state=42`, `n_jobs=-1` |
| Support Vector Machine | `SVC` | `kernel="rbf"`, `C=1.0`, `class_weight="balanced"`, `random_state=42` (ROC-AUC via `decision_function`) |

---

## 4. Verified Test-Set Results (Full 24-Feature Experiment)

Source: `reports/model_results.csv` (885 test students, 284 Dropout, 601 Not Dropout; sorted by Dropout Recall, then F1). Confusion matrix order: **TN, FP, FN, TP**.

| Model | Accuracy | Precision | Recall | F1 | ROC-AUC | TN | FP | FN | TP |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Logistic Regression | 0.758 | 0.604 | **0.718** | 0.656 | 0.836 | 467 | 134 | **80** | **204** |
| Support Vector Machine | 0.783 | 0.650 | 0.701 | **0.675** | **0.836** | 494 | 107 | 85 | 199 |
| Random Forest | **0.786** | 0.666 | 0.673 | 0.669 | 0.835 | 505 | **96** | 93 | 191 |
| Decision Tree | 0.749 | 0.601 | 0.651 | 0.625 | 0.758 | 478 | 123 | 99 | 185 |
| K-Nearest Neighbors | 0.745 | **0.693** | 0.366 | 0.479 | 0.725 | 555 | 46 | 180 | 104 |
| Dummy (most frequent) | 0.679 | 0.000 | 0.000 | 0.000 | 0.500 | 601 | 0 | 284 | 0 |

Full per-class precision, recall, F1, macro average, and weighted average reports for both `Not Dropout` (601) and `Dropout` (284) are saved in `reports/classification_reports.txt` and `reports/classification_reports.json`.

---

## 5. Uncertainty and Paired Bootstrap Comparisons

1,000 bootstrap resamples (`random_state = 42`) on the fixed test-set predictions quantify sampling uncertainty conditional on the trained models.

### 5.1 Per-Model 95% Bootstrap Confidence Intervals (`reports/model_results_bootstrap_ci.csv`)

| Model | Precision 95% CI | Recall 95% CI | F1 95% CI |
|---|---|---|---|
| Logistic Regression | [0.551, 0.656] | [0.665, 0.767] | [0.609, 0.698] |
| Support Vector Machine | [0.597, 0.700] | [0.647, 0.753] | [0.632, 0.716] |
| Random Forest | [0.611, 0.718] | [0.615, 0.732] | [0.622, 0.713] |
| Decision Tree | [0.546, 0.652] | [0.594, 0.707] | [0.577, 0.668] |
| K-Nearest Neighbors | [0.624, 0.761] | [0.311, 0.418] | [0.422, 0.532] |
| Dummy (most frequent) | [0.000, 0.000] | [0.000, 0.000] | [0.000, 0.000] |

### 5.2 Paired Bootstrap Differences vs. Logistic Regression (`reports/best_model_paired_differences.csv`)

Positive differences favor Logistic Regression; negative differences favor the compared model.

| Compared With | Recall Diff (95% CI) | F1 Diff (95% CI) | Precision Diff (95% CI) | Interpretation |
|---|---|---|---|---|
| Support Vector Machine | +0.018 [-0.026, +0.059] | -0.018 [-0.050, +0.014] | -0.047 [-0.081, -0.015] | No decisive recall or F1 gap; SVM has significantly higher precision. |
| Random Forest | +0.046 [+0.000, +0.094] | -0.013 [-0.049, +0.026] | -0.062 [-0.105, -0.021] | Recall favors LR (borderline at 0); RF has significantly higher precision; no clear F1 difference. |
| Decision Tree | +0.067 [+0.018, +0.119] | +0.031 [-0.010, +0.072] | +0.003 [-0.042, +0.048] | LR achieves significantly higher recall. |
| K-Nearest Neighbors | +0.351 [+0.292, +0.410] | +0.176 [+0.117, +0.236] | -0.091 [-0.158, -0.026] | LR substantially outperforms KNN on recall and F1; KNN misses 180 of 284 dropouts. |

---

## 6. Feature-Timing Caveat and Sensitivity Check

`Debtor` and `Tuition fees up to date` are grouped with enrollment attributes in UCI ID 697, but their exact recording timestamp is not guaranteed to be strictly pre-enrollment (they may reflect financial status updated after enrollment). Therefore, the full 24-feature run **must not** be presented as a confirmed enrollment-day prediction setting unless the institution verifies those two fields are available at enrollment.

Refitting all six pipelines on the same split **without** `Debtor` and `Tuition fees up to date` (`reports/sensitivity_without_financial_status.csv`, 22 predictors):

| Model | Accuracy | Precision | Recall | F1 | ROC-AUC | TN | FP | FN | TP |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Support Vector Machine | 0.715 | 0.543 | **0.718** | **0.618** | 0.781 | 429 | 172 | **80** | **204** |
| Logistic Regression | 0.698 | 0.522 | 0.711 | 0.602 | **0.785** | 416 | 185 | 82 | 202 |
| Decision Tree | 0.667 | 0.485 | 0.644 | 0.554 | 0.704 | 407 | 194 | 101 | 183 |
| Random Forest | 0.711 | 0.543 | 0.627 | 0.582 | 0.773 | 451 | 150 | 106 | 178 |
| K-Nearest Neighbors | 0.706 | 0.564 | 0.373 | 0.449 | 0.690 | 519 | 82 | 178 | 106 |
| Dummy (most frequent) | 0.679 | 0.000 | 0.000 | 0.000 | 0.500 | 601 | 0 | 284 | 0 |

**Key takeaway:** Removing both financial-status fields lowers ROC-AUC by ~0.05–0.06 (LR 0.836 → 0.785; SVM 0.836 → 0.781; RF 0.835 → 0.773) and reduces precision to ~0.52–0.54, while SVM (0.718) and Logistic Regression (0.711) maintain strong dropout recall.

---

## 7. Discrepancy Audit and Pre-Canva Review Checklist

### 7.1 Resolved Discrepancy: Random Forest False Positives
- **Source of discrepancy:** `attached_assets/Statistical_Comparison_LR_vs_RF_Final_1797288312540.docx`, Section 2 table listed Random Forest `FP = 150` while Section 3 listed `TN / FP / FN / TP = 505 / 96 / 93 / 191`.
- **Root cause:** `150` is Random Forest's false-positive count in the **sensitivity run** excluding `Debtor` and `Tuition fees up to date` (`reports/sensitivity_without_financial_status.csv`), mistakenly pasted into the full-feature six-model table.
- **Verified ground truth:** Full-feature Random Forest `FP = 96` (`TN = 505, FP = 96, FN = 93, TP = 191`).

### 7.2 Cross-Check Against Handoff / Canva Deck Numbers
- All six models' Accuracy, Precision, Recall, F1, ROC-AUC, and confusion matrices (`TN, FP, FN, TP`) quoted in the handoff brief (Section 8) match `reports/model_results.csv` exactly (including Random Forest `505, 96, 93, 191`).
- The paired bootstrap LR − RF differences quoted in the handoff brief (Section 9) match `reports/best_model_paired_differences.csv` exactly.

### 7.3 Remaining Items for User Review Before Updating Canva (Out of Scope for Automated Editing)
1. **Hyperparameters slide:** Confirm that KNN (`n_neighbors=7, weights="distance"`), Decision Tree (`max_depth=8, min_samples_split=10, class_weight="balanced", random_state=42`), and RBF SVM (`kernel="rbf", C=1.0, class_weight="balanced", random_state=42`) match `reports/model_hyperparameters.json`.
2. **Random Forest FP count:** Ensure every full-feature table and slide reports Random Forest `FP = 96` (and reserves `FP = 150` strictly for the sensitivity analysis without financial-status fields).
3. **Feature-timing caveat:** Ensure the deck notes that `Debtor` and `Tuition fees up to date` require institutional timing confirmation before calling the 24-feature setup strictly enrollment-day.
4. **Scope alignment:** Confirm no slide references the removed Tuition Payment Prediction module.

---

## 8. Recommendation and Limitations

- **Preliminary recommendation:** **Logistic Regression** is the highest-recall candidate in the full-feature run (0.718 recall, catching 204 of 284 dropouts with 80 missed and 134 false alarms; 38.2% of test students flagged). **RBF SVM** is a close alternative when outreach capacity is tighter (0.701 recall, highest F1 at 0.675, 107 false alarms). Because paired bootstrap intervals overlap on recall and F1, operational selection should reflect advisor capacity and relative error costs.
- **Limitations:**
  - Single Portuguese institution and single random split; no external or later-cohort temporal validation.
  - Baseline fixed hyperparameters and default decision thresholds (thresholds must be calibrated with advisors).
  - Personal attributes (`Gender`, `Age at enrollment`, `Nacionality`, `Marital status`, `Educational special needs`) are included without a fairness or subgroup disparity audit.
  - Educational research prototype only — must support human-reviewed outreach, never automated student labeling or punitive decisions.

---

## 9. Inventory of Changed Files and Generated Artifacts

### Preserved Original Backups
- `machine-learning/academic-early-warning/backups/original/data.csv`
- `machine-learning/academic-early-warning/backups/original/reports/*`
- `machine-learning/academic-early-warning/backups/original/SHA256SUMS.txt`

### Repaired Dataset and Executed Notebook
- `machine-learning/academic-early-warning/data.csv` (4 missing line breaks restored; 4,424 × 37 validated)
- `machine-learning/academic-early-warning/03_MiniProject_Nour.ipynb` (resilient CSV loader, full artifact export, executed end-to-end)

### Generated Reproducible Reports (`machine-learning/academic-early-warning/reports/`)
- `model_results.csv`
- `model_results_bootstrap_ci.csv`
- `best_model_paired_differences.csv`
- `sensitivity_without_financial_status.csv`
- `model_hyperparameters.json`
- `classification_reports.txt`
- `classification_reports.json`
- `run_info.json`
- `fig_01_original_outcome_distribution.png`
- `fig_02_model_metric_comparison.png`
- `fig_03_confusion_matrices.png`
- `fig_04_roc_curves.png`
- `AUDIT_AND_EVALUATION_SUMMARY.md` (this report)
- `README.md`

### Updated Repository Documentation and Scope Cleanup
- Removed `machine-learning/tuition-payment-prediction/` (obsolete empty scaffold)
- Updated `machine-learning/academic-early-warning/README.md`
- Updated `machine-learning/README.md`
- Updated `README.md`
- Updated `PROJECT_DOCUMENTATION_MASTER.md`
- Updated `PRESENTATION_CONTENT_DRAFT.md`
