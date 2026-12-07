# GPA Prediction

**UniCore area:** Academic Progress & Graduation Tracker  
**ML task:** Regression  
**Status:** Planning

## Problem statement

Estimate a student's future GPA from academic information that is legitimately available at the time the prediction is made. The prediction is intended as an academic planning signal, not as an official grade or a replacement for academic advising.

## Target variable

A numeric GPA for a clearly defined future period (for example, the next semester). The exact target and GPA scale must be confirmed after inspecting the selected dataset.

## Candidate features

Potential features may include previous semester GPA, completed-credit ratio, course workload, prior course grades, and attendance or assessment indicators when they are available before the prediction point.

The final feature list must be based on the actual dataset and must exclude information recorded after the prediction point.

## Candidate models

- DummyRegressor (baseline)
- Linear Regression
- Decision Tree Regressor
- Random Forest Regressor
- Gradient Boosting / XGBoost Regressor (if appropriate)

## Evaluation

Use MAE, RMSE, and R² together. Compare models on a held-out test set and explain the practical meaning of the errors.

## Workspace

- `data/`: dataset notes; keep raw data out of Git unless its license and privacy status permit sharing.
- `notebooks/`: exploration, preprocessing, training, and evaluation notebooks.
- `models/`: saved model artifacts, if needed.
- `reports/`: figures and evaluation summaries.

## Dataset status

No dataset has been approved yet. Validate the source, license, schema, target definition, and whether records represent students, courses, or student-semester observations before training.
