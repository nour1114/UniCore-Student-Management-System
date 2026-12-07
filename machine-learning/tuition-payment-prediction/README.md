# Tuition Payment Prediction

**UniCore area:** Tuition & Fees Management  
**ML task:** Classification  
**Status:** Planning

## Problem statement

Predict whether a tuition invoice is likely to be paid late, using only information available at the chosen prediction time. The intended use is to help authorized university staff identify cases that may need an early reminder or support. A prediction must not automatically trigger penalties or deny services.

## Target variable

A binary label such as:

- `0`: paid on or before the due date
- `1`: paid after the due date

The label can only be derived when a reliable payment date and due date are available. The team must define how unpaid or partially paid invoices are treated before building the target.

## Candidate features

Potential features include invoice amount, installment plan, scholarship/discount status, semester, and historical payment behavior calculated strictly from records preceding the invoice being predicted.

Do not use the current invoice's actual payment date, final payment status, or any post-due-date information as model inputs.

## Candidate models

- DummyClassifier (baseline)
- Logistic Regression
- Decision Tree Classifier
- Random Forest Classifier
- Gradient Boosting / XGBoost Classifier (if appropriate)

## Evaluation

Report precision, recall, F1-score, confusion matrix, and ROC-AUC where appropriate. Accuracy alone may be misleading if late payments are uncommon. Pay particular attention to recall and false positives, and explain the consequences of each error type.

## Workspace

- `data/`: dataset notes; keep raw data out of Git unless its license and privacy status permit sharing.
- `notebooks/`: exploration, target construction, preprocessing, training, and evaluation notebooks.
- `models/`: saved model artifacts, if needed.
- `reports/`: figures and evaluation summaries.

## Dataset status

No dataset has been approved yet. A university-specific public dataset is preferred. If a commercial invoice or synthetic dataset is used as a proxy, clearly disclose that it is not real university tuition-payment data and obtain instructor approval before treating it as the project dataset.
