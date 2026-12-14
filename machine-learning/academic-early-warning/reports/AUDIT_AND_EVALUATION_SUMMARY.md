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

## 8. Subgroup Fairness Audit (Logistic Regression & RBF SVM)

Source: `reports/fairness_subgroup_metrics.csv`, `reports/fairness_disparity_summary.csv`, and `reports/fig_05_fairness_subgroup_error_rates.png` (evaluated on the shared 885-student test set at default thresholds: Logistic Regression `p >= 0.50`, RBF SVM `decision_function >= 0.00`).

### 8.1 Subgroup Error-Rate Breakdown

| Attribute | Subgroup | N | Positives | Base Rate | LR Recall | LR Precision | LR FPR | LR FNR | SVM Recall | SVM Precision | SVM FPR | SVM FNR |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Gender | Female (0) | 564 | 138 | 0.245 | 0.652 | 0.570 | 0.160 | 0.348 | 0.630 | 0.630 | 0.120 | 0.370 |
| Gender | Male (1) | 321 | 146 | 0.455 | 0.781 | 0.633 | 0.377 | 0.219 | 0.767 | 0.667 | 0.320 | 0.233 |
| Age at enrollment | `<=19` | 412 | 84 | 0.204 | 0.560 | 0.511 | 0.137 | 0.440 | 0.405 | 0.642 | 0.058 | 0.595 |
| Age at enrollment | `20-24` | 240 | 69 | 0.288 | 0.652 | 0.570 | 0.199 | 0.348 | 0.638 | 0.620 | 0.158 | 0.362 |
| Age at enrollment | `25-34` | 132 | 71 | 0.538 | 0.901 | 0.646 | 0.574 | 0.099 | 0.915 | 0.637 | 0.607 | 0.085 |
| Age at enrollment | `35+` | 101 | 60 | 0.594 | 0.800 | 0.706 | 0.488 | 0.200 | 0.933 | 0.700 | 0.585 | 0.067 |
| Marital status | Single (1) | 775 | 226 | 0.292 | 0.695 | 0.584 | 0.204 | 0.305 | 0.655 | 0.649 | 0.146 | 0.345 |
| Marital status | Married (2) | 83 | 43 | 0.518 | 0.814 | 0.686 | 0.400 | 0.186 | 0.907 | 0.661 | 0.500 | 0.093 |
| Marital status | Divorced/Other (4–6)* | 27 | 15 | 0.556 | 0.800 | 0.667 | 0.500 | 0.200 | 0.800 | 0.632 | 0.583 | 0.200 |
| Nacionality | Portuguese (1) | 859 | 276 | 0.321 | 0.717 | 0.606 | 0.221 | 0.283 | 0.696 | 0.646 | 0.180 | 0.304 |
| Nacionality | Non-Portuguese (other)* | 26 | 8 | 0.308 | 0.750 | 0.545 | 0.278 | 0.250 | 0.875 | 0.778 | 0.111 | 0.125 |
| Educational special needs | No (0) | 875 | 282 | 0.322 | 0.716 | 0.603 | 0.224 | 0.284 | 0.702 | 0.649 | 0.180 | 0.298 |
| Educational special needs | Yes (1)* | 10 | 2 | 0.200 | 1.000 | 0.667 | 0.125 | 0.000 | 0.500 | 1.000 | 0.000 | 0.500 |

*\*Small-sample warning (`N < 30` or `Positives < 15`): point estimates have wide sampling uncertainty and should not be over-interpreted.*

### 8.2 Key Fairness Findings
- **Age at enrollment drives the largest disparity in both models, and RBF SVM amplifies it:** Base dropout rates rise from 20.4% (`<=19`) to 59.4% (`35+`). Both models heavily flag older students (high FPR) while missing younger dropouts (high FNR). Logistic Regression shows a 34.2 percentage-point Recall/FNR gap (`<=19` FNR 0.440 vs. `25-34` FNR 0.099) and a 43.7 pp FPR gap (`0.137` vs. `0.574`). RBF SVM's gap is wider: 52.9 pp Recall/FNR gap (missing 59.5% of dropouts aged `<=19`, 50 of 84) and 54.9 pp FPR gap (`0.058` vs. `0.607`).
- **Gender shows consistent ~13–14 pp FNR and ~20–22 pp FPR gaps:** Female students who drop out are missed more often (LR FNR 0.348 vs. Male 0.219; SVM FNR 0.370 vs. Male 0.233), while male non-dropouts experience higher false-alarm rates (LR FPR 0.377 vs. Female 0.160; SVM FPR 0.320 vs. Female 0.120).
- **Marital status tracks the age gradient:** Single students have lower recall / higher FNR than Married students in both models (LR Recall 0.695 vs. 0.814; SVM Recall 0.655 vs. 0.907).
- **Small-sample subgroups require pilot monitoring:** Non-Portuguese (`n = 26`, 8 dropouts; identical to `International = 1` in the test set) and Educational special needs (`n = 10`, 2 dropouts) are underpowered for formal disparity claims and must be tracked qualitatively during any advisor pilot.

---

## 9. Outreach Threshold Calibration & Advisor Capacity Operating Points

Source: `reports/threshold_sweep_metrics.csv`, `reports/advisor_capacity_operating_points.csv`, and `reports/fig_06_precision_recall_and_threshold_curves.png` (Precision–Recall Average Precision: Logistic Regression **AP = 0.748**, RBF SVM **AP = 0.747**; test base rate = 0.321).

At default thresholds, Logistic Regression (`p >= 0.50`) flags **38.2%** of the cohort (338/885) and RBF SVM (`decision_function >= 0.00`) flags **34.6%** (306/885). Comparing both models head-to-head at fixed advisor outreach capacity budgets:

| Advisor Capacity (Flagged Share) | Flagged Students | LR Threshold (`p`) | LR Caught (TP) | LR False Alarms (FP) | LR Recall | LR Precision | SVM Threshold (score) | SVM Caught (TP) | SVM False Alarms (FP) | SVM Recall | SVM Precision |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Top 10% | 88 | 0.919 | **82** | **6** | **0.289** | **0.932** | 1.137 | 80 | 8 | 0.282 | 0.909 |
| Top 15% | 133 | 0.841 | **115** | **18** | **0.405** | **0.865** | 0.776 | 110 | 23 | 0.387 | 0.827 |
| Top 20% | 177 | 0.715 | **144** | **33** | **0.507** | **0.814** | 0.613 | 140 | 37 | 0.493 | 0.791 |
| Top 25% | 221 | 0.649 | 163 | 58 | 0.574 | 0.738 | 0.396 | 163 | 58 | 0.574 | 0.738 |
| Top 30% | 266 | 0.589 | 177 | 89 | 0.623 | 0.665 | 0.181 | **182** | **84** | **0.641** | **0.684** |
| Top 35% | 310 | 0.536 | 192 | 118 | 0.676 | 0.619 | -0.019 | **201** | **109** | **0.708** | **0.648** |
| Top 40% | 354 | 0.486 | 209 | 145 | 0.736 | 0.590 | -0.179 | **214** | **140** | **0.754** | **0.605** |
| Top 50% | 442 | 0.386 | 234 | 208 | 0.824 | 0.529 | -0.438 | 234 | 208 | 0.824 | 0.529 |

**Calibration takeaways:**
- **Tight outreach capacity (10%–20% of students):** Logistic Regression outperforms RBF SVM in precision and dropouts caught per flagged student. At a 20% outreach cap (`p >= 0.715`, 177 students), Logistic Regression catches **50.7%** of all dropouts (144/284) with **81.4% precision** and only 33 false alarms.
- **Crossover at 25% capacity:** Both models perform identically at 25% flagged (163 caught, 58 false alarms, 57.4% recall, 73.8% precision, F1 = 0.646).
- **Broader outreach capacity (30%–40% of students):** RBF SVM catches 5–9 more dropouts with 5–9 fewer false alarms than Logistic Regression at the same flagged share (peaking at F1 = 0.677 at 35% capacity), though its sharper age-group disparity (`<=19` FNR 59.5% at default) should be weighed before deployment.

---

## 10. Recommendation and Limitations

### Final Recommendation

Based on the evaluation results, **Logistic Regression is the recommended model** because it achieved the highest Dropout Recall of 0.718, identifying 204 out of 284 students who eventually dropped out. This makes it suitable for the project's early-warning objective, where missing a student who may drop out (False Negative) is considered more costly than incorrectly flagging a student (False Positive). However, its Precision of 0.604 means that some flagged students will not belong to the actual Dropout class. SVM achieved the highest F1-score of 0.675, while Random Forest achieved the highest Accuracy of 0.786, making both reasonable alternatives depending on the evaluation priority. Logistic Regression was selected because Recall is the main priority of this project, and it also offers a relatively interpretable classification approach. The model should be used as a decision-support tool to help academic advisors identify students who may need additional support, rather than making decisions automatically. Finally, the results should be interpreted with caution because the dataset represents students from a single higher-education institution.

### Limitations and Pre-Pilot Guardrails
- **Single-institution, single-split evaluation:** No external or later-cohort temporal validation; evaluate on newer cohorts before institutional deployment.
- **Threshold calibration required with advisors:** Default thresholds flag 35%–38% of students; pilot thresholds should be chosen from `reports/advisor_capacity_operating_points.csv` to match actual advisor capacity (for example, `p >= 0.715` for a 20% outreach cap).
- **Subgroup disparities identified:** The fairness audit (`reports/fairness_subgroup_metrics.csv`) found substantial age and gender error-rate gaps (especially high FNR for students aged `<=19` and high FPR for older students) and small test samples for Non-Portuguese (`n = 26`) and Educational special needs (`n = 10`). Any pilot should monitor subgroup error rates and evaluate removing or auditing sensitive personal attributes.
- **Human-in-the-loop only:** Educational research prototype — must support supportive, human-reviewed outreach, never automated student labeling or punitive decisions.

---

## 11. Inventory of Changed Files and Generated Artifacts

### Preserved Original Backups
- `machine-learning/academic-early-warning/backups/original/data.csv`
- `machine-learning/academic-early-warning/backups/original/reports/*`
- `machine-learning/academic-early-warning/backups/original/SHA256SUMS.txt`

### Repaired Dataset and Executed Notebook
- `machine-learning/academic-early-warning/data.csv` (4 missing line breaks restored; 4,424 × 37 validated)
- `machine-learning/academic-early-warning/03_MiniProject_Nour.ipynb` (resilient CSV loader, full artifact export, fairness audit, threshold calibration, executed end-to-end)

### Generated Reproducible Reports (`machine-learning/academic-early-warning/reports/`)
- `model_results.csv`
- `model_results_bootstrap_ci.csv`
- `best_model_paired_differences.csv`
- `sensitivity_without_financial_status.csv`
- `fairness_subgroup_metrics.csv`
- `fairness_disparity_summary.csv`
- `threshold_sweep_metrics.csv`
- `advisor_capacity_operating_points.csv`
- `model_hyperparameters.json`
- `classification_reports.txt`
- `classification_reports.json`
- `run_info.json`
- `fig_01_original_outcome_distribution.png`
- `fig_02_model_metric_comparison.png`
- `fig_03_confusion_matrices.png`
- `fig_04_roc_curves.png`
- `fig_05_fairness_subgroup_error_rates.png`
- `fig_06_precision_recall_and_threshold_curves.png`
- `AUDIT_AND_EVALUATION_SUMMARY.md` (this report)
- `README.md`

### Updated Repository Documentation and Scope Cleanup
- Removed `machine-learning/tuition-payment-prediction/` (obsolete empty scaffold)
- Updated `machine-learning/academic-early-warning/README.md`
- Updated `machine-learning/README.md`
- Updated `README.md`
- Updated `PROJECT_DOCUMENTATION_MASTER.md`
- Updated `PRESENTATION_CONTENT_DRAFT.md`
