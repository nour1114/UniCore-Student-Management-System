# Academic Early Warning Classification

**ML Session 03 Mini-Project | Nour Elsayed**

## Objective

Build a binary classifier that identifies students who may eventually drop out, so academic advisors can consider offering supportive follow-up. The positive class is `Dropout` (1); the negative class is `Not Dropout` (0), combining `Enrolled` and `Graduate`.

This is an educational research prototype, not a validated system for decisions about individual students.

## Dataset

- Source: UCI Machine Learning Repository, [Predict Students' Dropout and Academic Success](https://archive.ics.uci.edu/dataset/697/predict+students+dropout+and+academic+success)
- Dataset ID: 697
- DOI: [10.24432/C5MC89](https://doi.org/10.24432/C5MC89)
- License: CC BY 4.0
- Included file: `data.csv` (4,424 rows, 36 predictor columns, and the original `Target` column).

The notebook converts the original three outcomes into a binary target. It excludes all 12 first- and second-semester curricular-performance columns, leaving 24 predictors (17 categorical and 7 numerical). It does not create an arbitrary GPA threshold.

## Methodology

- Stratified 80/20 train/test split with `random_state=42` (3,539 training rows and 885 test rows).
- The same split is used for every model.
- Categorical features are one-hot encoded; numerical features are imputed and scaled where appropriate.
- Preprocessing is contained in `Pipeline` and `ColumnTransformer`, fitted on training data only.
- Models: DummyClassifier baseline, Logistic Regression, K-Nearest Neighbors, Decision Tree, Random Forest, and RBF Support Vector Machine.
- Metrics: Accuracy, Precision, Dropout Recall, F1, ROC-AUC, and confusion-matrix counts.
- Additional analysis: bootstrap confidence intervals and a sensitivity check excluding financial-status features.

## Main test-set results

| Model | Accuracy | Precision | Recall | F1 | ROC-AUC | FN | FP |
|---|---:|---:|---:|---:|---:|---:|---:|
| Logistic Regression | 0.758 | 0.604 | **0.718** | 0.656 | 0.836 | **80** | 134 |
| Support Vector Machine | 0.783 | 0.650 | 0.701 | **0.675** | 0.836 | 85 | 107 |
| Random Forest | **0.786** | 0.666 | 0.673 | 0.669 | 0.835 | 93 | 96 |
| Decision Tree | 0.749 | 0.601 | 0.651 | 0.625 | 0.758 | 99 | 123 |
| K-Nearest Neighbors | 0.745 | **0.693** | 0.366 | 0.479 | 0.725 | 180 | 46 |
| Dummy (most frequent) | 0.679 | 0.000 | 0.000 | 0.000 | 0.500 | 284 | 0 |

**Recommended candidate: Logistic Regression** when the priority is to miss as few eventual dropouts as possible. It detects 204 of the 284 dropout cases in the test set and misses 80. Its precision is 0.604, so it also creates 134 false alarms. The SVM is a reasonable alternative when a higher F1 and fewer false alarms are preferred. The top three classifiers have very similar ROC-AUC values, and the bootstrap analysis cautions against treating the ranking as definitive.

## Important feature-timing caveat

The main experiment includes `Debtor` and `Tuition fees up to date`. Their availability at the exact enrollment-time prediction point must be confirmed by the institution. The supplementary analysis in `reports/sensitivity_without_financial_status.csv` removes both fields; in that variant, the SVM has the highest Dropout Recall (0.718), while Logistic Regression has recall 0.711. The main results should therefore not be described as strictly enrollment-time-only unless the timing of these two fields is verified.

## Repository structure

```
academic-early-warning/
├── 03_MiniProject_Nour.ipynb
├── data.csv
├── requirements.txt
└── reports/
    ├── README.md
    ├── model_results.csv
    ├── model_results_bootstrap_ci.csv
    ├── best_model_paired_differences.csv
    └── sensitivity_without_financial_status.csv
```

The notebook generates the charts and additional run metadata under `reports/` when executed.

## Run locally

```bash
pip install -r requirements.txt
jupyter notebook 03_MiniProject_Nour.ipynb
```

In Jupyter, select **Kernel → Restart & Run All** to reproduce the notebook outputs and regenerate report artifacts.

## Limitations and responsible use

- The dataset comes from one Portuguese higher-education institution. A single random split does not establish generalization to SAMS or other institutions.
- No external-institution or later-cohort validation has been performed.
- Hyperparameters and the default decision threshold were not tuned on the test set.
- Features include personal attributes. Fairness and error rates across student groups have not been audited.
- Predictions should only support human-reviewed, supportive outreach. They must not be used to penalize students or make automatic high-stakes decisions.
