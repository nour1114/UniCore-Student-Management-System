# UniCore Machine Learning Modules

This directory contains the machine-learning work planned as an extension of the existing UniCore Student Management System. It does not replace or narrow the main UniCore project.

## Planned modules

| Module | ML task | UniCore area | Status |
|---|---|---|---|
| [GPA Prediction](gpa-prediction/README.md) | Regression | Academic Progress & Graduation Tracker | Planning |
| [Tuition Payment Prediction](tuition-payment-prediction/README.md) | Classification | Tuition & Fees Management | Planning |

## Shared workflow

1. Define the prediction problem and the point in time when a prediction is made.
2. Find and validate a suitable tabular dataset.
3. Document its source, license, features, target, and limitations.
4. Explore and clean the data.
5. Prepare features and split the data without leakage.
6. Train baseline and comparison models.
7. Evaluate results with task-appropriate metrics.
8. Document findings and, if required, prepare a prototype/API integration.

## Data and privacy rules

- Do not commit confidential, personally identifiable, or real student/payment records.
- Do not commit large raw datasets unless their license and repository policy explicitly allow it.
- Keep dataset source links and download instructions in the relevant module documentation.
- Clearly label synthetic or proxy datasets. Never describe them as real university records.
- Avoid target leakage: only use information that would be available at the intended prediction time.

## Current status

Both modules are planning scaffolds. Dataset selection, target definitions, and implementation will be finalized after reviewing the course requirements and validating the available data.
