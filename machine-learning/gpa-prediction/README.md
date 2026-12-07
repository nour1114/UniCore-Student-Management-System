# GPA Prediction

**UniCore area:** Academic Progress & Graduation Tracker  
**ML task:** Regression (candidate task; target validation pending)  
**Status:** Dataset audit and descriptive diagnostics documented; executable EDA/preprocessing and model experiments are next.

## Project objective

Investigate whether academic course-grade information can support a defensible GPA estimation or prediction task. The intended use is an academic-planning signal, not an official grade or a replacement for academic advising.

The project must distinguish between:
- **Future GPA prediction:** predictors are available before the target GPA is measured.
- **GPA reconstruction/estimation:** the supplied GPA is calculated from grades already included among the predictors.

The task must not be described as future prediction until the target's definition, calculation, and measurement time are verified.

## Dataset

The current candidate source is the Mendeley dataset *Dataset on determinants of cumulative academic performance*, dataset ID 66m55bj4zp, using the supplied Version 2 archive for this project.

The supplied coded workbook was audited as 1,656 rows × 57 columns, with 50 semester-coded course-grade columns and a candidate GPA column. The dataset is described as anonymized administrative records from an automotive engineering program at an application-oriented university in Vietnam. It is not SAMS student data.

Important unresolved issues:
- The supplied dataset description reports 56 variables while the coded workbook has 57 columns.
- The supplied workbook does not establish the exact GPA formula or measurement time.
- A coded course-grade zero may represent an actual zero grade or an unavailable comparable observation; it must not be silently reinterpreted.
- One exact duplicate row was detected and requires provenance review.
- Some course-code mappings and one course-credit value remain unresolved.

See [Dataset Audit](./DATASET_AUDIT_COMPLETE.md), [Target Validation](./TARGET_VALIDATION.md), and [Results](./RESULTS.md).

## Candidate experiments

| Scenario | Candidate inputs | Candidate target |
|---|---|---|
| After Semester 6 | Course grades from semesters 1–6 (43 initial features) | GPA (unconfirmed) |
| After Semester 7 | Course grades from semesters 1–7 (48 initial features) | GPA (unconfirmed) |

These are research scenarios, not approved prediction setups. Semester 8 grades are excluded from both scenarios.

## Workflow

1. **Research and target validation:** verify the source, target meaning, GPA formula, target timestamp, zero semantics, and prediction cutoff.
2. **EDA:** inspect target and feature distributions, grade/zero patterns, correlations, outliers, duplicates, and semester-level structure.
3. **Preprocessing:** preserve raw data; document any duplicate, missing-value, zero, or feature-handling decision; prevent leakage by fitting learned transformations on training data only.
4. **Regression experiments:** compare mean/median baselines, linear and regularized regression, and a small set of tree-based regressors using a justified validation strategy.
5. **Evaluation:** report MAE, RMSE, and R² on validation and held-out test data; inspect residuals and feature importance where appropriate.
6. **Documentation and presentation:** record methodology, experiment settings, actual results, limitations, and the final interpretation.

## Candidate models

- Mean and median regression baselines
- Linear Regression
- Ridge Regression
- Elastic Net
- Random Forest Regressor
- Extra Trees Regressor
- Gradient Boosting Regressor
- HistGradientBoosting Regressor

The candidate registry is not evidence that these models have been trained. Model selection must be based on executed experiments and a consistent evaluation protocol.

## Evaluation

Use MAE, RMSE, and R² together. Keep the test set untouched during model selection. If repeated observations per student are discovered, use a student-grouped split. The supplied files currently do not provide a reliable student identifier, so the split design must be documented as a limitation unless additional evidence is obtained.

## Workspace

- data/: local source files and processed data; do not commit student-level records unless license and privacy terms explicitly permit it.
- notebooks/: validation, baseline, preprocessing, training, evaluation, and comparison notebooks.
- models/: optional saved model artifacts.
- reports/: figures and final evaluation outputs.
- DATASET_AUDIT_COMPLETE.md: data audit.
- TARGET_VALIDATION.md: target definition and leakage gate.
- PREPROCESSING_PLAN.md: preprocessing decisions and workflow.
- MODELING_PLAN.md: candidate models and evaluation strategy.
- RESULTS.md: completed descriptive diagnostics and pending ML results.

## Current status

| Workstream | Status |
|---|---|
| Dataset selection and audit | Completed provisionally |
| Descriptive average diagnostics | Completed; not ML model results |
| EDA visual analysis | Not yet executed in final reproducible notebook |
| Target definition/timing | Unresolved |
| Final preprocessing execution | Pending |
| Regression model training | Pending target/task decision |
| Test evaluation and model selection | Pending |
| Final report and presentation | Structure to be completed after actual model results |

## Important research rule

Never invent model scores or describe arithmetic diagnostics as trained-model performance. If the target cannot be validated as prospective, reframe the task transparently as GPA reconstruction/estimation and explain the implications.
