# GPA Prediction - Preprocessing Plan

**Date:** 7 December 2026  
**Project:** UniCore Student Management System  
**Related documents:** [DATASET_AUDIT_COMPLETE.md](./DATASET_AUDIT_COMPLETE.md) · [TARGET_VALIDATION.md](./TARGET_VALIDATION.md)  
**Status:** Plan documented; final preprocessing and model training are not yet approved.

## 1. Objective

Define a reproducible, conservative preprocessing workflow for the GPA dataset. The workflow must preserve the original records, prevent data leakage, and avoid making unsupported assumptions about zero values, missing grades, or the GPA target.

This document is a plan, not evidence that every step has already been executed.

## 2. Source files and immutable raw layer

Use the harmonized coded workbook as the primary numeric source and the labeled workbook/course dictionary as reference material for interpreting course names.

Recommended local project layout:

```text
gpa-prediction/
├── data/
│   ├── raw/              # Original source files; do not edit
│   ├── interim/          # Reproducible intermediate outputs
│   └── processed/        # Final model-ready data, after approval
├── notebooks/
│   └── UniCore_GPA_Dataset_Validation.ipynb
├── models/
├── reports/
├── DATASET_RESEARCH.md
├── DATASET_AUDIT_COMPLETE.md
├── TARGET_VALIDATION.md
└── PREPROCESSING_PLAN.md
```

Do not publish raw student-level records to the public repository unless the dataset license, privacy terms, and redistribution permissions explicitly allow it. Keep a copy of the original files unchanged and record their version/source.

## 3. Preprocessing principles

1. Never overwrite the raw source data.
2. Keep a reproducible record of every transformation.
3. Do not drop students or columns merely to improve metrics.
4. Do not convert zero grades to missing values until their meaning is confirmed.
5. Do not remove the 17 records with `GPA = 0` without authoritative evidence.
6. Do not infer missing course credits or silently resolve ambiguous course names.
7. Separate data cleaning from feature engineering and model fitting.
8. Fit data-dependent transformations using training data only.

## 4. Planned workflow

### Step 1 - Load and verify source data

- Load the coded workbook into a DataFrame.
- Record source filename, dataset version, row count, column count, and column names.
- Verify the expected 1,656 records, 50 course-grade columns, and `GPA` field.
- Confirm course-grade values are within the documented 0-4 range.
- Keep a copy/hash of the original input where practical.

**Expected output:** source verification summary and a reproducible loading cell.

### Step 2 - Preserve identifiers and row traceability

The supplied coded workbook does not expose a reliable student identifier. Do not create a fake student ID and treat it as a real identifier.

A temporary row index may be added solely for traceability within the notebook, but it must not be used as a model feature. Do not use it to link records across dataset versions unless an authoritative key exists.

### Step 3 - Handle duplicate records

The audit found one exact duplicate row.

- Flag and inspect the duplicate against the source.
- Do not automatically drop it in the primary dataset.
- If a later experiment removes it, report that as a separate sensitivity analysis and compare results.
- Do not use row order as evidence that one duplicate is invalid.

**Current decision:** preserve the duplicate until its provenance is understood.

### Step 4 - Handle missing values

In the coded workbook, the 50 course-grade columns and `GPA` have no missing values. The discipline fields have substantial missingness and are excluded from candidate features.

- Do not impute values in the target.
- Do not impute course grades unless missingness is observed in a future approved dataset version.
- If missing feature values arise, inspect their meaning first.
- Any imputer must be fitted on the training partition only, preferably inside a scikit-learn Pipeline.
- Do not use the labeled workbook's blank cells to overwrite numeric values in the coded workbook.

### Step 5 - Handle zero values

There are 3,118 zero course-grade cells and 17 records with `GPA = 0`.

Two interpretations of course-grade zero remain possible in the documentation:
- A genuine grade of zero.
- No comparable observation available.

Therefore:
- Preserve zeros in the canonical audit dataset.
- Do not globally replace zeros with NaN.
- Do not globally treat zeros as failures or absences.
- Keep the two previously tested zero-handling scenarios as diagnostics only.
- Do not select one scenario as the official interpretation without source confirmation.

If the source owner clarifies that zero has mixed meanings, a separate explicit availability/status field or documented row-level rule will be required. A numeric zero alone is not enough to infer which meaning applies.

### Step 6 - Validate course names and credit mappings

- Use the coded column names as stable source identifiers.
- Keep the labeled workbook and course dictionary as reference sources.
- Maintain a mapping table with source code, candidate full name, evidence, confidence/status, and notes.
- Keep ambiguous mappings flagged, especially `PI_AMP_6`, `GE_GP_4`, `SK_SE_5`, and `PI_APE_6`.
- Do not invent a meaning for `APC` when it is absent from the supplied dictionary.
- Credit-weighted experiments may use only features with documented credit values.
- `SM_APC_6` remains excluded from weighted comparisons until its credit value is verified.
- Record the exact supplementary credit-dictionary version/source.

### Step 7 - Select features by prediction cutoff

Candidate feature sets:
- After semester 6: 43 course-grade columns.
- After semester 7: 48 course-grade columns.

For an after-semester-6 scenario, use only semester 1-6 course grades. For after-semester-7, use only semester 1-7 course grades. Semester 8 courses must not enter either feature set.

Exclude from the current candidate feature sets:
- `GPA` from X (it is the candidate target only).
- `BirthPlace`, `Sex`, `Academic Years` (constant in this dataset or not currently justified).
- `ScholarshipRecipientsCount`, `DisciplineForm`, `DisciplineTypeName` (availability/timing or missingness concerns).
- Semester 8 courses for the proposed earlier cutoffs.

These are candidate features only. They become approved predictors only after target timing is confirmed.

### Step 8 - Define X and y only after target approval

- `X`: approved course features available by the prediction cutoff.
- `y`: a precisely defined GPA value measured after that cutoff.
- Confirm that no input feature is calculated using information recorded after the prediction time.
- If GPA is calculated from the same input grades, label the task as reconstruction/estimation rather than future prediction.

**This step is currently blocked** because the target's definition and recording time are unknown.

### Step 9 - Train/test split and leakage prevention

Only after target approval:
- Define the evaluation protocol before trying models.
- If multiple records per student or time points are later identified, split by student and/or time to prevent the same student's information appearing in both train and test.
- If records are independent student-level snapshots, use a reproducible train/validation/test split; preserve the test set until final evaluation.
- Use a fixed random seed and document split proportions.
- Fit imputation, scaling, feature selection, and any other learned preprocessing on training data only.
- Use a Pipeline/ColumnTransformer where appropriate.
- Never fit transformations on the full dataset before splitting.

The absence of a student identifier and longitudinal target history limits the evaluation designs that can currently be justified.

### Step 10 - Scaling and encoding

The proposed feature set is numeric course grades, so categorical encoding is not required for those columns.

- Linear models, distance-based models, and some regularized models may benefit from scaling.
- Tree-based models generally do not require feature scaling.
- If scaling is used, fit it on training data only within a Pipeline.
- Do not scale the target unless the selected model requires it; if scaled, inverse-transform predictions before reporting GPA metrics.
- Do not encode demographic fields unless their inclusion is justified and approved.

### Step 11 - Model-ready data checks

Before fitting any model, verify:
- X contains only approved predictors.
- y contains only valid target observations under the approved target definition.
- No target or post-cutoff columns appear in X.
- Feature columns and data types are as expected.
- No accidental row-order mismatch exists between X and y.
- No duplicate or missing handling occurred silently.
- Training-only transformations are correctly pipelined.
- The test set has not influenced model selection or preprocessing.

## 5. Baselines and evaluation plan (after approval)

The audit's simple and weighted averages are descriptive diagnostics, not trained predictive baselines.

After the target is approved:
1. Establish a simple, transparent baseline appropriate to the prediction task (for regression, for example, predicting the training-set mean or median).
2. Evaluate candidate regression models using the same data splits and metrics.
3. Report MAE, RMSE, and R² together; do not rely on correlation alone.
4. Compare semester-6 and semester-7 cutoffs only under clearly defined and equivalent evaluation protocols.
5. Use cross-validation on the training data for model selection where appropriate.
6. Evaluate the final selected model once on the untouched test set.
7. Report uncertainty and limitations, not only a single score.

No model is selected or trained in this plan.

## 6. Reproducibility checklist

- [ ] Record exact dataset version and source files.
- [ ] Keep raw source files unchanged and out of public Git unless redistribution is authorized.
- [ ] Record the course-credit dictionary version and mapping.
- [ ] Resolve or explicitly retain course-name ambiguity flags.
- [ ] Obtain target definition, formula, and measurement time.
- [ ] Obtain authoritative interpretation of zero-coded grades.
- [ ] Approve feature cutoffs relative to the target timestamp.
- [ ] Define train/validation/test strategy before model fitting.
- [ ] Put all learned preprocessing inside a Pipeline fitted on training data.
- [ ] Save random seeds, package versions, and experiment configurations.
- [ ] Keep results and model artifacts separate from raw data.

## 7. Current status

| Workstream | Status |
|---|---|
| Source and schema audit | Completed |
| Missingness and duplicate audit | Completed |
| Zero-value diagnostics | Completed; semantics unresolved |
| Course mapping review | Completed provisionally; some mappings unresolved |
| Arithmetic and weighted diagnostics | Completed |
| Target definition and timing | **Unresolved** |
| Final feature approval | Pending target validation |
| Final preprocessing execution | Not started |
| Train/test split | Not started |
| Model training | **On hold** |

## 8. Final decision

The preprocessing policy is defined, but the final model-ready dataset must not be produced and model training must not begin until the target definition/timing and zero semantics are sufficiently clarified, or the project is explicitly reframed as a reconstruction/estimation task with its limitations stated.

The canonical dataset remains unchanged. All diagnostic scenarios are retained for transparency and reproducibility.
