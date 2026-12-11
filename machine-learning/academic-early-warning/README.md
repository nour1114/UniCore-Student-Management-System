# Academic Early Warning Classification

Mini-project for the ML Session 03 requirements.

## Objective
Predict `Dropout` vs `Not Dropout` using enrollment-related student records. The positive class is `Dropout` (1); `Not Dropout` (0) combines `Enrolled` and `Graduate`.

## Dataset
UCI Machine Learning Repository, *Predict Students' Dropout and Academic Success* (ID 697), DOI: https://doi.org/10.24432/C5MC89, CC BY 4.0.

The included `data.csv` is converted from the original semicolon-delimited file to comma-separated CSV (4,424 rows, 36 features + `Target`, no missing values, no duplicate rows). Original target labels are retained; the notebook derives the binary target. One source column name contains a trailing tab (`Daytime/evening attendance`); the notebook strips whitespace from column names.

## Project structure
```
03_MiniProject_Nour.ipynb   executed notebook (outputs included)
data.csv                    dataset
requirements.txt            Python dependencies
reports/
  model_results.csv                         test-set metrics + confusion counts
  model_results_bootstrap_ci.csv            95% bootstrap intervals
  best_model_paired_differences.csv         paired bootstrap differences
  sensitivity_without_financial_status.csv  robustness check without financial fields
  run_info.json                             library versions, split sizes, seed

The notebook also generates four plots in `reports/` when run; these figures are reproducible outputs rather than separately committed files.
```

## Important methodology
- Excludes all 12 first- and second-semester curricular-unit performance columns, leaving 24 retained features (17 categorical, 7 numerical). No GPA thresholds are used.
- The timing of `Debtor` and `Tuition fees up to date` is uncertain. Therefore, these fields are retained in the main comparison but evaluated separately in a sensitivity check without them. Do not describe the full feature set as strictly available at initial enrollment unless the institution confirms this timing.
- Integer-coded categorical features (e.g. course, application mode, parents' qualification/occupation, marital status, nationality) are one-hot encoded rather than treated as continuous numbers.
- Uses one stratified 80/20 train/test split, `random_state=42`, shared by all models (3,539 train / 885 test; 284 Dropout cases in the test set).
- Imputation, scaling, and one-hot encoding are inside sklearn `Pipeline`/`ColumnTransformer` objects and are fitted on training data only.
- Includes a `DummyClassifier` baseline and five classifiers: Logistic Regression, K-Nearest Neighbors, Decision Tree, Random Forest, and RBF SVM. Hyperparameters are fixed in advance; nothing is tuned on the test set.
- Evaluates Accuracy, Precision, Recall, F1, ROC-AUC, and confusion-matrix counts on the same test set (positive class = Dropout).
- Prioritizes Dropout Recall while considering precision, F1, false negatives, and false positives.

## Results (test set, positive class = Dropout)
Produced by the notebook and saved in `reports/model_results.csv`; sorted by Recall, then F1.

| Model | Accuracy | Precision | Recall | F1 | ROC-AUC | FN | FP |
|---|---|---|---|---|---|---|---|
| Logistic Regression | 0.758 | 0.604 | 0.718 | 0.656 | 0.836 | 80 | 134 |
| Support Vector Machine | 0.783 | 0.650 | 0.701 | 0.675 | 0.836 | 85 | 107 |
| Random Forest | 0.786 | 0.666 | 0.673 | 0.669 | 0.835 | 93 | 96 |
| Decision Tree | 0.749 | 0.601 | 0.651 | 0.625 | 0.758 | 99 | 123 |
| K-Nearest Neighbors | 0.745 | 0.693 | 0.366 | 0.479 | 0.725 | 180 | 46 |
| Dummy (most frequent) | 0.679 | 0.000 | 0.000 | 0.000 | 0.500 | 284 | 0 |

**Recommended candidate:** Logistic Regression (highest Dropout Recall: 204 of 284 dropouts caught, 80 missed, 134 false alarms). SVM is a close alternative with fewer false alarms and the highest F1. The differences among the top three models are small relative to test-set uncertainty; see the notebook's bootstrap analysis.

## Run
```bash
pip install -r requirements.txt
jupyter notebook 03_MiniProject_Nour.ipynb
```
Then use *Kernel → Restart & Run All*. Running the notebook regenerates the reports.

Headless alternative:
```bash
jupyter nbconvert --to notebook --execute 03_MiniProject_Nour.ipynb --inplace
```

## Limitations
- Educational prototype based on one Portuguese higher-education institution, evaluated with a single random split and no external or later-cohort validation. It is not validated for student-level decisions and should only support human-reviewed outreach.
- Removing `Debtor` and `Tuition fees up to date` lowers ROC-AUC (Logistic Regression 0.836 to 0.785; SVM 0.836 to 0.781) and precision, while recall remains around 0.71 to 0.72. Confirm field availability before deployment.
- Models use default decision thresholds and untuned hyperparameters; thresholds should be set with advisors according to outreach capacity.
- Several features describe personal characteristics (gender, age, nationality, marital status, special needs); fairness across student groups has not been audited.
- The system should support human-reviewed outreach, never automatic labels or high-stakes decisions about students.

## Attribution
UCI Machine Learning Repository: *Predict Students' Dropout and Academic Success*, ID 697.  
DOI: https://doi.org/10.24432/C5MC89  
License: CC BY 4.0.
