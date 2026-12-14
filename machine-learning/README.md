# UniCore Machine Learning Modules

This directory contains the two machine-learning research modules associated with the UniCore Student Management System. Both modules are kept separate and are not integrated into the UniCore web demo.

## Modules

| Module | ML task | Related area | Status |
|---|---|---|---|
| [GPA Prediction](gpa-prediction/README.md) | Regression | Academic Progress & Graduation Tracker | Exploratory experiments documented |
| [Academic Early Warning](academic-early-warning/README.md) | Binary classification | Student support / dropout risk research | Verified end-to-end |

*(Note: Tuition Payment Prediction was removed from the project scope.)*

## Academic Early Warning

The [Academic Early Warning module](academic-early-warning/README.md) uses the UCI Predict Students' Dropout and Academic Success dataset (ID 697; 4,424 records, 24 enrollment-related predictors after excluding 12 semester curricular-unit columns). It compares a Dummy majority-class baseline against five classifiers (Logistic Regression, RBF SVM, Random Forest, Decision Tree, and K-Nearest Neighbors) on a shared stratified 80/20 split (`random_state=42`) with leakage-free preprocessing pipelines.

In the verified full-feature run, Logistic Regression achieved the highest Dropout Recall (0.718, 204/284 dropouts caught, 80 FN, 134 FP, ROC-AUC 0.836) and RBF SVM achieved the highest F1 (0.675, 0.701 recall, 85 FN, 107 FP, ROC-AUC 0.836). See the [module README](academic-early-warning/README.md) and [audit summary](academic-early-warning/reports/AUDIT_AND_EVALUATION_SUMMARY.md) for exact hyperparameters, bootstrap intervals, financial-status sensitivity analysis, feature-timing caveats, and limitations.

This is an educational research prototype based on one Portuguese institution. It is not validated for use with UniCore or for individual student decisions.

## Shared workflow

1. Define the prediction problem and the point in time when a prediction is made.
2. Validate the dataset source, license, features, target, and limitations.
3. Explore and preprocess the data.
4. Split the data without leakage.
5. Train a baseline and comparison models.
6. Evaluate with task-appropriate metrics.
7. Document findings and limitations before any prototype integration.

## Data and privacy rules

- Do not commit confidential, personally identifiable, or real student/payment records.
- Only include public datasets when their license permits redistribution, and preserve attribution.
- Clearly label synthetic or proxy datasets. Never describe them as real university records.
- Avoid target leakage: only use information available at the intended prediction time.
- Do not use experimental predictions to penalize students or make automatic high-stakes decisions.
