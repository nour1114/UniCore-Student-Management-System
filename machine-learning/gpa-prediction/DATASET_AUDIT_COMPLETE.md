# GPA Prediction - Complete Dataset Audit & Validation Report

**Audit date:** 7 December 2026  
**Project:** UniCore Student Management System  
**Dataset:** *Dataset on determinants of cumulative academic performance and academic status in higher education*  
**Dataset DOI:** [10.17632/66m55bj4zp.2](https://doi.org/10.17632/66m55bj4zp.2)  
**Status:** Exploratory audit completed. Model training is on hold pending target validation.

> **Supersedes the earlier draft:** This report corrects the provenance description in the earlier `DATASET_AUDIT.md`. The underlying student records are anonymized administrative data, not synthetic records. Synthetic records/examples in supplementary documentation must not be confused with the actual dataset records.

## 1. Executive summary

The supplied coded workbook contains 1,656 student-level records, 57 columns, 50 course-grade columns across eight semesters, and one overall `GPA` field. The audit covered structure, missingness, duplicates, grade zeros, course-code mapping, candidate feature sets, arithmetic averages, credit-weighted averages, and leakage/target validity.

Key conclusions:
- The dataset description reports 56 variables, while the inspected workbooks contain 57 columns. This discrepancy remains unresolved.
- All 50 coded course-grade columns are populated; grades range from 0 to 4.
- There are 3,118 zero course-grade cells and 17 records with GPA = 0.
- Later-version documentation says a coded zero may mean an actual grade of zero or that no comparable observation was available. Zero semantics are therefore unresolved.
- Candidate feature cutoffs were prepared after semesters 6 (43 features) and 7 (48 features).
- On identical credit-documented feature subsets, simple and weighted averages were compared fairly. Including zeros, the simple average had lower MAE/RMSE and higher R² for both cutoffs.
- These are descriptive arithmetic diagnostics, not ML model scores and not proof of the official GPA formula.
- The exact definition, formula, and recording time of the supplied GPA field remain unconfirmed.

**Decision:** Keep all records and zeros unchanged, document the limitations, and do not train a model until the target definition/timing is established.

## 2. Source and provenance

The supplied ZIP contains:
- `README.txt`
- `01_processed_dataset_labeled.xlsx`
- `02_processed_dataset_harmonized_coded.xlsx`
- `03_course_dictionary.xlsx`
- Supplementary SmartPLS output images.

The dataset describes anonymized administrative academic records from an automotive engineering program at an application-oriented university in Vietnam. Do not describe the actual student-level records as synthetic. Synthetic records/examples appearing in supplementary documentation are separate from the underlying dataset.

The supplied Mendeley record is Version 2:
- https://data.mendeley.com/datasets/66m55bj4zp/2
- DOI: 10.17632/66m55bj4zp.2

A later record/version is available at https://data.mendeley.com/datasets/66m55bj4zp/5. Later-version documentation may clarify preprocessing or credits, but it must not automatically be assumed to describe every field or processing detail in the supplied V1/V2 workbook. Always identify which version supports a claim.

## 3. Files and observed structure

| File | Observed contents |
|---|---|
| `01_processed_dataset_labeled.xlsx` | 1,656 rows × 57 columns; readable course names |
| `02_processed_dataset_harmonized_coded.xlsx` | 1,656 rows × 57 columns; standardized course codes |
| `03_course_dictionary.xlsx` | 63 rows × 2 columns: abbreviation and meaning |
| `README.txt` | Dataset description/documentation |

The dataset description says 56 variables, while the inspected workbooks have 57 columns. This may be an index/counting convention discrepancy; do not delete a column without verifying it.

The course dictionary in the supplied ZIP maps abbreviations to meanings but does not include credit values. Credit values used in the weighted diagnostic came from a supplementary variable dictionary. Keep that source/version distinction explicit.

## 4. Schema and data-quality results

The coded workbook contains contextual fields (`BirthPlace`, `Sex`, `Academic Years`), 50 course-grade columns with semester suffixes `_1` through `_8`, and other fields (`GPA`, `ScholarshipRecipientsCount`, `DisciplineForm`, `DisciplineTypeName`).

| Check | Result |
|---|---:|
| Rows | 1,656 |
| Columns | 57 |
| Course-grade columns | 50 |
| Missing GPA | 0 |
| GPA minimum / maximum | 0 / 3.480769 |
| GPA mean | 2.399169 |
| GPA standard deviation | 0.509589 |
| GPA median | 2.485028 |
| GPA Q1 / Q3 | 2.269493 / 2.683003 |
| Unique GPA values | 1,413 |
| GPA = 0 records | 17 |
| Exact duplicate rows | 1 |
| Missing DisciplineForm | 1,577 |
| Missing DisciplineTypeName | 1,517 |
| Academic Years | 4 for all records |

The coded workbook has no missing values in the 50 course-grade columns. The labeled workbook has blank course-grade cells and is used as an auxiliary naming/cross-check source, not as the primary numeric feature matrix.

### Course-grade zeros by semester

| Semester | Course columns | Zero cells | Positive cells | Zero share |
|---:|---:|---:|---:|---:|
| 1 | 7 | 457 | 11,135 | 3.94% |
| 2 | 8 | 1,008 | 12,240 | 7.61% |
| 3 | 5 | 134 | 8,146 | 1.62% |
| 4 | 6 | 109 | 9,827 | 1.10% |
| 5 | 8 | 1,052 | 12,196 | 7.94% |
| 6 | 9 | 236 | 14,668 | 1.58% |
| 7 | 5 | 109 | 8,171 | 1.32% |
| 8 | 2 | 13 | 3,299 | 0.39% |
| **Total** | **50** | **3,118** | **91,682** | **3.29%** |

There are 17 GPA-zero records. They also contain positive course grades, so their GPA values cannot be explained simply by all course grades being zero.

| GPA group | Students | Mean course zeros/student | Median | Min | Max |
|---|---:|---:|---:|---:|---:|
| GPA > 0 | 1,639 | 1.8200 | 1 | 0 | 19 |
| GPA = 0 | 17 | 7.9412 | 7 | 2 | 12 |

Correlation between GPA and total course-grade zero count:
- All records: -0.758781
- Excluding GPA-zero records: -0.758482

This is descriptive association only. It does not establish zero semantics or causation.

**Data handling decision:** retain the 17 GPA-zero records, retain course-grade zeros, and do not convert zeros to missing values without source evidence. The single exact duplicate row is flagged for review and was not automatically deleted. The two discipline fields have substantial missingness and unclear timing, so they are excluded from candidate features.

## 5. Course-code mapping review

The coded workbook is the primary numeric source. The labeled workbook is auxiliary for readable names and cross-checks. Most mappings were strong, but some remain ambiguous:

| Code | Issue | Treatment |
|---|---|---|
| `SM` | Reused for a subject group and multiple course meanings | Resolve using full code and semester |
| `AEE` | Dictionary lists two possible meanings | Flag as ambiguous |
| `APC` | No matching abbreviation in supplied dictionary | Do not invent a definition |
| `GE_GP_4` | Candidate General Politics match score 0.628231 | Provisional |
| `SK_SE_5` | Candidate Safety and Environment match score 0.914378 | Verify |
| `PI_AMP_6` | Candidate Automotive Major Project match score 0.893325 conflicts with dictionary meaning Advanced Automotive Electricity Practice | Unresolved |
| `PI_APE_6` | Candidate Automotive Practice and Experiment match score 0.288425 | Weak match; verify |

Numeric cross-checks found coded zeros matching labeled zeros, not labeled blanks or positive values. Many positive coded values correspond to blanks in the labeled workbook. Four uncertain mappings aligned within 0.05 after rounding labeled values to one decimal place. Numeric correspondence does not prove the semantic course name.

## 6. Candidate feature sets and prediction cutoffs

Candidate target: `GPA`. The proposed cutoffs use only courses completed up to the selected semester.

**After Semester 6: 43 features**
```python
features_sem6 = [
    'FE_TM_1', 'GE_NDSE_1', 'FE_DG_1', 'GE_GC_1', 'FL_E1_1',
    'GE_AM1_1', 'GE_P1_1', 'FE_TMach_2', 'SM_AEE_2', 'FE_ET_2',
    'FE_SM_2', 'FL_E2_2', 'GE_AM2_2', 'FE_MS_2', 'FE_ED_2',
    'FE_MC_3', 'FE_PMM_3', 'FE_H_3', 'GE_BI_3', 'FL_E3_3',
    'GE_GP_4', 'SM_AC_4', 'SK_CS_4', 'FE_ME_4', 'SM_AET_4',
    'FL_E4_4', 'SK_SE_5', 'FE_CAD_5', 'SK_MO_5', 'PI_AEE_5',
    'FL_E5_5', 'GE_P2_5', 'GE_RG_5', 'PI_MEP_5', 'SM_FAD_6',
    'SM_AS_6', 'SM_AStr_6', 'SM_APC_6', 'SM_WD_6', 'SM_AH_6',
    'PI_APE_6', 'FL_ESP_6', 'PI_AMP_6'
]
```

**After Semester 7: 48 features**, consisting of the above 43 plus:
```python
features_sem7 = features_sem6 + [
    'SM_AT_7', 'SM_TD_7', 'SM_AECS_7', 'SM_AMRT_7', 'PI_AAEP_7'
]
```

Excluded from candidate feature sets:
- `BirthPlace`, `Sex`, `Academic Years` (constant across records)
- Semester 8: `PI_IP_8`, `PI_CPGT_8`
- `ScholarshipRecipientsCount`, `DisciplineForm`, `DisciplineTypeName`

Feature-set assertions passed in the validation notebook. Semester 8 courses are excluded from earlier cutoffs. This does not prove that the GPA target was measured after semester 8.

## 7. Simple arithmetic-average diagnostics

These compare the supplied GPA to an unweighted mean of selected course grades. They are not ML model scores.

| Experiment | Zero handling | Students | Correlation | MAE | RMSE | R² |
|---|---|---:|---:|---:|---:|---:|
| After S6 | Including zeros | 1,656 | 0.7031 | 0.2125 | 0.3754 | 0.4570 |
| After S6 | Excluding zeros | 1,656 | 0.4540 | 0.2118 | 0.4570 | 0.1951 |
| After S7 | Including zeros | 1,656 | 0.6969 | 0.1635 | 0.3759 | 0.4557 |
| After S7 | Excluding zeros | 1,656 | 0.4614 | 0.1954 | 0.4676 | 0.1575 |

Including zeros produces a stronger correlation with the supplied GPA. This does not establish that zeros are actual grades or that the source GPA is calculated as a simple average.

## 8. Credit-weighted diagnostics

Credit values came from a supplementary variable dictionary, not the supplied course dictionary. `SM_APC_6` was excluded because its credit value was unavailable.

| Cutoff | Features used | Total credits | Students |
|---|---:|---:|---:|
| After S6 | 42 | 129 | 1,656 |
| After S7 | 47 | 142 | 1,656 |

Implementation:
- **Including zeros:** sum(grade × credit) / sum(all selected credits).
- **Excluding zeros:** zero observations are removed from both weighted numerator and corresponding credit denominator.

Weighted-only results:

| Experiment | Zero handling | Features | Credits | Correlation | MAE | RMSE | R² |
|---|---|---:|---:|---:|---:|---:|---:|
| After S6 | Including zeros | 42 | 129 | 0.7055 | 0.2484 | 0.3865 | 0.4243 |
| After S6 | Excluding zeros | 42 | 129 | 0.4546 | 0.2409 | 0.4546 | 0.2037 |
| After S7 | Including zeros | 47 | 142 | 0.7030 | 0.1991 | 0.3779 | 0.4498 |
| After S7 | Excluding zeros | 47 | 142 | 0.4650 | 0.2078 | 0.4548 | 0.2032 |

### Fair comparison on identical feature subsets

Both methods below use the same credit-documented features and the same 1,656 students.

| Experiment | Zero handling | Method | Features | Correlation | MAE | RMSE | R² |
|---|---|---|---:|---:|---:|---:|---:|
| After S6 | Including zeros | Simple | 42 | 0.7057 | **0.2234** | **0.3768** | **0.4528** |
| After S6 | Including zeros | Weighted | 42 | 0.7055 | 0.2484 | 0.3865 | 0.4243 |
| After S6 | Excluding zeros | Simple | 42 | 0.4537 | **0.2166** | 0.4559 | 0.1992 |
| After S6 | Excluding zeros | Weighted | 42 | 0.4546 | 0.2409 | **0.4546** | **0.2037** |
| After S7 | Including zeros | Simple | 47 | 0.6992 | **0.1697** | **0.3748** | **0.4588** |
| After S7 | Including zeros | Weighted | 47 | 0.7030 | 0.1991 | 0.3779 | 0.4498 |
| After S7 | Excluding zeros | Simple | 47 | 0.4604 | **0.1952** | 0.4654 | 0.1655 |
| After S7 | Excluding zeros | Weighted | 47 | 0.4650 | 0.2078 | **0.4548** | **0.2032** |

Interpretation:
- With zeros included, simple average has lower MAE/RMSE and higher R² at both cutoffs.
- With zeros excluded, weighted average has slightly higher correlation, lower RMSE, and higher R²; simple average has lower MAE.
- No consistent evidence shows that credit weighting improves agreement with the supplied GPA.
- Retain simple average as a descriptive baseline diagnostic and weighted average as an alternative. Neither is asserted to be the official GPA formula.
- Zero handling remains unresolved.

## 9. Leakage and target-validity assessment

### Temporal leakage
A semester-6 prediction must not use semester 7 or 8 grades. A semester-7 prediction must not use semester 8 grades. The candidate feature lists respect those cutoffs. However, the dataset has only one GPA field and its recording time is not established, so the temporal relationship between features and target remains unverified.

### Mathematical target reconstruction
If GPA is calculated cumulatively from the same course grades used as predictors, a model may reconstruct an aggregation formula rather than forecast a future academic outcome. This changes the research question and interpretation of model performance.

### Unconfirmed target details
For the supplied workbook, the following are not yet established:
- Whether `GPA` is semester GPA, cumulative GPA, or final cumulative GPA.
- Exact semester/date when GPA was recorded.
- Official GPA formula and whether credit weights are used.
- Treatment of repeated courses, retakes, withdrawals, and unavailable grades.
- Meaning of zero course-grade codes in each case.

**Model training is blocked until target definition and timing are clarified.**

## 10. Decisions and current status

| Item | Decision |
|---|---|
| Primary numeric source | Harmonized coded workbook |
| Auxiliary mapping source | Labeled workbook |
| Course dictionary | Use for meanings; retain ambiguity flags |
| Course-grade zeros | Preserve; do not recode automatically |
| GPA-zero records | Preserve all 17 |
| Exact duplicate | Flag for review; do not automatically delete |
| After-S6 feature set | 43 candidate features |
| After-S7 feature set | 48 candidate features |
| Simple average | Descriptive baseline diagnostic |
| Weighted average | Alternative diagnostic |
| `SM_APC_6` | Excluded from credit-based comparisons due to missing credit |
| Demographic/discipline fields | Excluded from candidate features |
| Model training | **On hold pending target validation** |

## 11. Remaining actions

1. Confirm the meaning, formula, and recording time of `GPA` for the exact dataset version.
2. Confirm zero-code semantics.
3. Verify the supplementary credit dictionary's provenance/version and resolve course mappings, especially `PI_AMP_6`.
4. Clarify the 56-variable versus 57-column discrepancy and inspect the single exact duplicate row before final preprocessing.

If source documentation/authors cannot resolve these questions, retain them as explicit dataset limitations and revise the task definition rather than assuming answers.

## 12. Reproducibility and repository organization

Retain the Colab validation notebook with the project. It should include loading/structure checks, missingness and duplicate checks, feature-set construction, course mapping review, zero diagnostics, arithmetic/weighted average diagnostics, and the target/leakage approval gate.

Recommended location:
`machine-learning/gpa-prediction/notebooks/UniCore_GPA_Dataset_Validation.ipynb`

Supporting docs:
- `DATASET_RESEARCH.md`: source research and dataset selection rationale.
- `DATASET_AUDIT_COMPLETE.md`: this complete audit and validation report.
- `data/README.md`: dataset file inventory, provenance, version, and access notes.

Do not commit raw student-level data to a public repository unless licensing, privacy, and redistribution permissions have been checked.

## 13. References

1. Nguyen, T.H.H., Ngo, T.D., Hoang, D.K., Dang, T.H., & Nguyen, T.K.S. (2026). *Dataset on determinants of cumulative academic performance and academic status in higher education* [Data set]. Mendeley Data, Version 2. https://doi.org/10.17632/66m55bj4zp.2
2. Mendeley Data later-version record: https://data.mendeley.com/datasets/66m55bj4zp/5

---

**Final conclusion:** The exploratory audit and diagnostic comparisons are complete. The dataset is not yet approved for model training because target definition/timing and zero-code semantics are not sufficiently established. The simple average is the current descriptive baseline diagnostic, not the claimed official GPA formula.
