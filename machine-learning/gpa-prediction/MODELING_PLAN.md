# GPA Prediction - Modeling Plan

**Date:** 7 December 2026  
**Project:** UniCore Student Management System  
**Related documents:** [DATASET_AUDIT_COMPLETE.md](./DATASET_AUDIT_COMPLETE.md) · [TARGET_VALIDATION.md](./TARGET_VALIDATION.md) · [PREPROCESSING_PLAN.md](./PREPROCESSING_PLAN.md)  
**Status:** Candidate modeling strategy documented; training is blocked pending target validation.

## 1. Purpose

This document defines how candidate models will be selected and evaluated if the GPA target is validated as a genuine prediction target.

The available dataset contains 1,656 anonymized student records and candidate course-grade features for semester-6 and semester-7 cutoffs. Its target timing and exact GPA definition are not yet confirmed. Therefore, the models below are candidates, not approved or trained models.

## 2. Modeling gate: define the task first

Before training, confirm all of the following:

- What does the `GPA` column represent: semester GPA, cumulative GPA at a specific point, or final cumulative GPA?
- When was it measured relative to each course-grade feature?
- What formula was used to calculate it?
- Are course grades in the selected feature set already part of the calculation of the supplied GPA?
- What does a course-grade value of zero mean in the source system?
- Is there one row per student, and can this be verified with a reliable identifier?

### Task decision

| Confirmed situation | Appropriate task |
|---|---|
| GPA is measured after the feature cutoff and is not calculated from information already in X | Future GPA regression may be valid |
| GPA is calculated from the same course grades in X | GPA reconstruction/estimation, not future prediction |
| A reliable future academic-status label exists | Classification may be considered as a separate task |
| Timing, formula, or zero semantics remain unknown | Do not train or claim predictive performance |

**Current decision:** training remains on hold. Do not present any score from the arithmetic diagnostics as a model result.

## 3. Candidate feature scenarios

### Scenario A - After semester 6

- Candidate input: 43 course-grade columns from semesters 1-6.
- Semester 7 and semester 8 grades must be excluded.
- Intended interpretation: prediction made after semester 6, only if the target is measured later.

### Scenario B - After semester 7

- Candidate input: 48 course-grade columns from semesters 1-7.
- Semester 8 grades must be excluded.
- Intended interpretation: prediction made after semester 7, only if the target is measured later.

Feature lists and exact column assertions are maintained in the dataset audit. The final lists must be imported from one version-controlled source rather than manually recreated in multiple notebooks.

## 4. Baseline models

Baselines establish the minimum performance a more complex model must beat.

### Baseline 1 - Training mean

Predict the mean GPA from the training data for every observation. This is a simple reference for regression.

### Baseline 2 - Training median

Predict the training median GPA for every observation. This is less sensitive to extreme target values.

### Baseline 3 - Transparent arithmetic estimate (conditional)

The audit tested simple and credit-weighted averages of course grades. These are descriptive diagnostics only.

They may be included as reconstruction references only if the official GPA calculation and credit mapping are confirmed. Until then:
- Do not call them official GPA calculations.
- Do not use their full-dataset scores as held-out model performance.
- Recalculate any comparison within each training/evaluation split if it becomes a legitimate baseline.

## 5. Candidate regression models

The dataset is relatively small (1,656 rows), with numeric course-grade features. Begin with interpretable and regularized models, then compare a small number of tree-based methods.

| Model | Why consider it | Main considerations |
|---|---|---|
| Linear Regression | Simple reference for linear relationships | Can be unstable with correlated course grades |
| Ridge Regression | Regularizes correlated numeric features | Tune regularization strength |
| Elastic Net | Combines L1/L2 regularization and can reduce weak coefficients | Tune alpha and l1_ratio |
| Decision Tree Regressor | Captures nonlinear rules and is easy to visualize | High overfitting risk; constrain depth and leaf size |
| Random Forest Regressor | Captures nonlinear interactions with limited preprocessing | Tune tree count, depth, and leaf size |
| Extra Trees Regressor | Useful randomized tree ensemble comparison | Tune complexity; check stability |
| HistGradientBoosting Regressor | Gradient-boosted tree candidate | Tune conservatively on this dataset size |

Optional: CatBoost Regressor may be evaluated if the environment supports it and the team can document the dependency and configuration. It is not a requirement for a strong project.

Do not add many models merely to make the experiment look larger. A small, carefully evaluated comparison is more defensible.

## 6. Models not currently recommended

- Deep neural networks: the current sample size and feature structure do not justify starting with a neural network.
- Complex stacking or blending: unnecessary before reliable single-model baselines exist.
- Classification models: no validated class label or decision threshold is currently available.
- Models using semester-8 grades for semester-6/7 predictions: invalid due to future-information leakage.
- Models using row index or post-cutoff information: invalid predictors.

## 7. Evaluation protocol

The split strategy depends on confirming the unit of observation and whether repeated records per student exist.

### If one independent row per student is confirmed

A possible initial protocol is:
- Hold out a test set once, for example 20%.
- Use only the remaining training portion for model selection.
- Use 5-fold cross-validation on training data.
- Fix and document the random seed.
- Evaluate the selected model once on the untouched test set.

### If repeated records per student exist

Use a group-based split by student identifier. No student identifier is currently available in the supplied workbook, so this protocol cannot yet be guaranteed.

### If the target is longitudinal

Use a time-aware evaluation design that respects the actual prediction date and target date. Do not randomly mix future and past observations.

The final split percentages and validation design must be fixed before model comparisons begin.

## 8. Metrics

For a validated GPA regression task, report:

- **MAE:** average absolute prediction error, in GPA points.
- **RMSE:** penalizes larger errors more strongly, in GPA points.
- **R²:** proportion of target variance explained relative to the evaluation-set mean baseline.
- **Pearson correlation:** supplementary measure of linear association, not a replacement for error metrics.

Use the same test observations for every model. Report cross-validation mean and variability, plus final test metrics. Round consistently and state the GPA scale.

Do not rank models by correlation alone. A high correlation can coexist with poor calibration or large prediction errors.

## 9. Hyperparameter tuning

Tune only a small, justified set of parameters using training data and cross-validation.

Examples:
- Ridge: `alpha`.
- Elastic Net: `alpha`, `l1_ratio`.
- Decision Tree: `max_depth`, `min_samples_leaf`.
- Random Forest / Extra Trees: `n_estimators`, `max_depth`, `min_samples_leaf`, and feature-sampling strategy.
- HistGradientBoosting: `learning_rate`, `max_iter`, `max_leaf_nodes`, and `l2_regularization`.

Use a reproducible search space and a fixed random seed where applicable. Avoid tuning against the test set.

## 10. Preprocessing by model

- Keep all learned preprocessing inside a scikit-learn Pipeline.
- Scale features for Ridge and Elastic Net.
- Tree-based models generally do not require scaling.
- Do not impute or transform zero values until their semantics are confirmed.
- Do not fit scalers, imputers, feature selectors, or other transformations on the full dataset before splitting.
- If the target is scaled for a specific experiment, inverse-transform predictions before reporting metrics.

## 11. Model interpretation and diagnostics

For the final candidate model, inspect:
- Actual versus predicted GPA plot.
- Residual distribution and residuals versus predicted values.
- MAE/RMSE by relevant, justified GPA ranges.
- Overfitting gap between training, cross-validation, and test results.
- Feature importance or coefficients, with appropriate caveats.

For linear models, inspect coefficient signs and magnitude after accounting for feature scaling. For tree models, use permutation importance on held-out data where appropriate. Treat feature importance as model behavior, not proof of causality.

Do not infer sensitive or causal conclusions from feature importance.

## 12. Semester-6 versus semester-7 comparison

Compare the two cutoffs only if:
- Both use the same validated target definition.
- Both respect the actual target timestamp.
- Both use equivalent split logic and evaluation observations where possible.
- Neither includes information unavailable at its prediction cutoff.

Report the trade-off between earlier prediction and predictive accuracy. Do not claim that semester 7 is inherently better merely because it has five additional features.

## 13. Experiment tracking

For each experiment, record:

| Field | Required information |
|---|---|
| Experiment ID | Unique name, e.g. `S6_RIDGE_V1` |
| Target definition | Exact target and measurement time |
| Feature cutoff | Semester 6 or 7 |
| Feature count | Exact approved number |
| Zero policy | Source-backed rule |
| Split strategy | Random, grouped, or time-aware |
| Random seed | Exact value |
| Preprocessing | Pipeline steps and fitted-on partition |
| Model | Estimator and version |
| Hyperparameters | Full configuration |
| Metrics | CV and untouched test metrics |
| Notes | Limitations, anomalies, and interpretation |

Save experiment configurations and metrics in `reports/`. Save model artifacts in `models/` only after a valid evaluation and only if data/privacy terms permit.

## 14. Proposed notebook sequence

1. `01_target_and_data_checks.ipynb` - confirm approved target, schema, feature cutoff, and data quality.
2. `02_baselines.ipynb` - evaluate mean/median and any approved arithmetic baseline without leakage.
3. `03_linear_models.ipynb` - Linear Regression, Ridge, and Elastic Net.
4. `04_tree_models.ipynb` - Decision Tree, Random Forest, Extra Trees, and optional boosting.
5. `05_model_comparison_and_interpretation.ipynb` - compare validated experiments, inspect errors, and prepare presentation figures.

Do not run notebooks 2-5 as predictive modeling experiments until the modeling gate is passed.

## 15. Current status

| Item | Status |
|---|---|
| Dataset audit | Completed |
| Preprocessing policy | Documented |
| Target definition and timing | Unresolved |
| Zero-value semantics | Unresolved |
| Final feature approval | Pending |
| Evaluation split | Pending |
| Baseline training | Not started |
| Candidate model training | Not started |
| Final model selection | Not started |

## 16. Go / no-go checklist

Model training may begin only when all required items are checked:

- [ ] Target meaning, formula, and measurement timestamp are documented.
- [ ] It is clear whether the task is future prediction or reconstruction.
- [ ] Zero-grade semantics are documented or the analysis is explicitly limited to a justified scenario.
- [ ] Feature columns are available at the stated prediction cutoff.
- [ ] The observation unit and split strategy are justified.
- [ ] The preprocessing pipeline prevents leakage.
- [ ] Baselines and evaluation metrics are defined in advance.
- [ ] Dataset usage and privacy restrictions are respected.

**Final decision:** this plan prepares the experiment design but does not authorize training. If target validation shows that GPA is calculated from the same grades used as predictors, reframe the work as GPA reconstruction and make that limitation explicit in the report and presentation.
