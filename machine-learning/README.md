# UniCore Machine Learning Modules

This directory contains machine-learning work related to the UniCore Student Management System and course mini-projects.

## Modules

| Module | ML task | Related area | Status |
|---|---|---|---|
| [GPA Prediction](gpa-prediction/README.md) | Regression | Academic Progress & Graduation Tracker | Planning |
| [Tuition Payment Prediction](tuition-payment-prediction/README.md) | Classification | Tuition & Fees Management | Existing scaffold |
| [Academic Early Warning](academic-early-warning/README.md) | Binary classification | Student support / dropout risk research | Mini-project added |

## Academic Early Warning

The [Academic Early Warning mini-project](academic-early-warning/README.md) uses the UCI Predict Students' Dropout and Academic Success dataset. It compares a Dummy baseline with five classifiers, uses a stratified train/test split and preprocessing pipelines, and reports Dropout-focused metrics.

This is an educational research prototype based on one Portuguese institution. It is not validated for use with UniCore or for individual student decisions. See the module README for dataset attribution, results, feature-timing caveats, and limitations.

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
