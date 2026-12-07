# GPA Prediction — Results and Diagnostic Findings

**Project:** UniCore Student Management System  
**Module:** GPA Prediction  
**Status:** Dataset audit and descriptive baseline diagnostics completed; machine-learning training is not yet approved.

> **Important:** The metrics in this report are descriptive comparisons between course-grade averages and the supplied GPA column. They are **not** machine-learning model performance results, and they do not establish that GPA can be predicted prospectively.

## 1. Executive summary

The supplied coded dataset contains 1,656 anonymized student records and 57 columns. It includes 50 course-grade columns across eight semesters and a GPA column. The supplied workbook does not establish the exact GPA formula or the point in the students' academic timeline at which GPA was measured.

Two diagnostic questions were examined before model training:

1. How closely do simple and credit-weighted course-grade averages agree with the supplied GPA?
2. How sensitive are those comparisons to treating grade zeros as valid values versus excluding them?

The comparisons show moderate positive agreement when zeros are included, and substantially weaker agreement when zeros are excluded. Credit weighting does not consistently improve agreement over a simple average. The meaning of zero remains unresolved, so neither treatment can yet be declared correct.

## 2. Dataset audit snapshot

| Item | Finding |
|---|---:|
| Records | 1,656 |
| Columns in coded workbook | 57 |
| Course-grade columns | 50 |
| Academic semesters represented | 1–8 |
| Missing GPA values | 0 |
| GPA minimum / maximum | 0 / 3.4808 |
| GPA mean | 2.3992 |
| GPA standard deviation | 0.5096 |
| GPA median | 2.4850 |
| GPA = 0 records | 17 |
| Exact duplicate rows | 1 |
| Missing course-grade cells in coded workbook | 0 |
| Zero-valued course-grade cells | 3,118 |
| Positive course-grade cells | 91,682 |

The dataset description reports 56 variables, while the coded workbook has 57 columns. This discrepancy remains unresolved.

The dataset is described as anonymized administrative data from an automotive engineering program at an application-oriented university in Vietnam. Synthetic examples appear in supplementary documentation, but the student records in the supplied workbook should not be described as synthetic.

**Source:** Mendeley Data, DOI [10.17632/66m55bj4zp.2](https://doi.org/10.17632/66m55bj4zp.2), supplied dataset version 2. A later dataset record/version exists; its supplementary documentation should not be assumed to prove the exact target definition in the supplied workbook.

## 3. Target and feature design

The candidate target column is `GPA`. However, the supplied files do not confirm:

- Whether GPA is cumulative or semester-specific.
- The exact formula used to calculate GPA.
- Whether the GPA value was recorded after semester 6, semester 7, semester 8, or another point.
- Whether all course grades used as predictors were already included in the calculation of the target GPA.

Two candidate feature cutoffs were defined:

| Candidate experiment | Course semesters included | Initial feature count |
|---|---|---:|
| After Semester 6 | Semesters 1–6 | 43 |
| After Semester 7 | Semesters 1–7 | 48 |

For the credit-weighted comparison, one course without a usable credit value was excluded:

| Experiment | Features used in matched comparison | Total credits |
|---|---:|---:|
| After Semester 6 | 42 | 129 |
| After Semester 7 | 47 | 142 |

The Semester 8 courses were not included in either candidate cutoff. Demographic and other non-course columns were also excluded from these initial grade-average diagnostics.

**Target-validation gate:** Model training should remain blocked until the target definition and its timing are confirmed. If the supplied GPA is calculated from the same course grades used as features, a model may simply approximate the GPA calculation rather than forecast a future academic outcome. That would be a different project claim.

## 4. Zero-value audit

The coded workbook contains 3,118 zero-valued course-grade cells and 91,682 positive course-grade cells. Zero frequency varies by semester:

| Semester | Zero cells | Positive cells | Zero percentage |
|---|---:|---:|---:|
| 1 | 457 | 11,135 | 3.94% |
| 2 | 1,008 | 12,240 | 7.61% |
| 3 | 134 | 8,146 | 1.62% |
| 4 | 109 | 9,827 | 1.10% |
| 5 | 1,052 | 12,196 | 7.94% |
| 6 | 236 | 14,668 | 1.58% |
| 7 | 109 | 8,171 | 1.32% |
| 8 | 13 | 3,299 | 0.39% |

There are 17 records with GPA equal to zero. These records also contain positive course grades, so GPA = 0 cannot safely be interpreted as an entirely empty student record.

The dataset's later supplementary documentation indicates that a coded zero may represent either an actual grade of zero or the absence of a comparable observation. This makes automatic zero-to-missing conversion unsafe without additional evidence.

For that reason, both treatments were retained as sensitivity scenarios:

- **Including zeros:** zero remains a numeric grade in the average.
- **Excluding zeros:** zero-valued grades are omitted from both the numerator and denominator when calculating the average.

Neither scenario is confirmed as the official interpretation.

## 5. Simple-average diagnostics

These calculations compare the unweighted average of the selected course grades with the supplied GPA. They are descriptive diagnostics, not trained prediction models.

### Initial feature-set comparison

| Experiment | Zero handling | Students | Correlation | MAE | RMSE | R² |
|---|---|---:|---:|---:|---:|---:|
| After Semester 6 | Including zeros | 1,656 | 0.7031 | 0.2125 | 0.3754 | 0.4570 |
| After Semester 6 | Excluding zeros | 1,656 | 0.4540 | 0.2118 | 0.4570 | 0.1951 |
| After Semester 7 | Including zeros | 1,656 | 0.6969 | 0.1635 | 0.3759 | 0.4557 |
| After Semester 7 | Excluding zeros | 1,656 | 0.4614 | 0.1954 | 0.4676 | 0.1575 |

The feature counts in this initial diagnostic were 43 for the Semester 6 cutoff and 48 for the Semester 7 cutoff.

## 6. Credit-weighted diagnostics

A credit-weighted average was calculated using available course-credit information from supplementary documentation. The course `SM_APC_6` was excluded because a usable credit value was unavailable.

| Experiment | Zero handling | Features | Credits | Students | Correlation | MAE | RMSE | R² |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| After Semester 6 | Including zeros | 42 | 129 | 1,656 | 0.7055 | 0.2484 | 0.3865 | 0.4243 |
| After Semester 6 | Excluding zeros | 42 | 129 | 1,656 | 0.4546 | 0.2409 | 0.4546 | 0.2037 |
| After Semester 7 | Including zeros | 47 | 142 | 1,656 | 0.7030 | 0.1991 | 0.3779 | 0.4498 |
| After Semester 7 | Excluding zeros | 47 | 142 | 1,656 | 0.4650 | 0.2078 | 0.4548 | 0.2032 |

## 7. Fair matched comparison: simple vs. weighted average

To make the comparison fair, simple and weighted averages were recalculated using the same features and the same 1,656 students in each scenario.

| Experiment | Zero handling | Average type | Features | Students | Correlation | MAE | RMSE | R² |
|---|---|---|---:|---:|---:|---:|---:|---:|
| After Semester 6 | Including zeros | Simple | 42 | 1,656 | 0.7057 | 0.2234 | 0.3768 | 0.4528 |
| After Semester 6 | Including zeros | Weighted | 42 | 1,656 | 0.7055 | 0.2484 | 0.3865 | 0.4243 |
| After Semester 6 | Excluding zeros | Simple | 42 | 1,656 | 0.4537 | 0.2166 | 0.4559 | 0.1992 |
| After Semester 6 | Excluding zeros | Weighted | 42 | 1,656 | 0.4546 | 0.2409 | 0.4546 | 0.2037 |
| After Semester 7 | Including zeros | Simple | 47 | 1,656 | 0.6992 | 0.1697 | 0.3748 | 0.4588 |
| After Semester 7 | Including zeros | Weighted | 47 | 1,656 | 0.7030 | 0.1991 | 0.3779 | 0.4498 |
| After Semester 7 | Excluding zeros | Simple | 47 | 1,656 | 0.4604 | 0.1952 | 0.4654 | 0.1655 |
| After Semester 7 | Excluding zeros | Weighted | 47 | 1,656 | 0.4650 | 0.2078 | 0.4548 | 0.2032 |

### Interpretation

- When zeros are included, the simple average has lower MAE and RMSE and higher R² in both matched cutoff comparisons.
- When zeros are excluded, the weighted average has slightly higher correlation and R² and slightly lower RMSE, while the simple average has lower MAE.
- Credit weighting therefore does not consistently improve agreement with the supplied GPA.
- The zero-handling choice has a much larger effect on the results than the choice between simple and weighted averaging.

These findings do not establish which calculation is academically correct. The official GPA formula and zero semantics must be verified independently.

## 8. Conclusions supported by the current analysis

1. The dataset is usable for further investigation, but the target definition and timing need confirmation.
2. Zero-valued course grades are a material data-quality question and must not be silently converted to missing values or treated as confirmed failures.
3. Including zeros produces substantially stronger correlation with the supplied GPA in the current descriptive comparisons.
4. Credit weighting does not consistently outperform a simple average in the matched comparisons.
5. These averages are diagnostic baselines only. No machine-learning model has been trained or evaluated yet.
6. A prospective GPA-prediction claim requires a clearly defined prediction point and a target measured after that point.

## 9. Limitations and unresolved questions

- Exact GPA formula and measurement timing are not documented in the supplied workbook.
- Zero may have more than one meaning in the coded data.
- The dataset description and workbook column count differ.
- Some course abbreviations are ambiguous or unresolved in the available course dictionary.
- Course-credit information was not available for every course.
- The data comes from one automotive engineering program at one university in Vietnam; generalization to other universities or majors is not established.
- No model training, held-out test evaluation, or prospective validation has been completed.
- The descriptive comparisons use the supplied GPA as a reference and should not be presented as independent predictions.

## 10. Next steps

### Required before model training

1. Confirm the exact GPA formula with the dataset documentation or provider.
2. Confirm when the GPA target was measured relative to the semester-grade features.
3. Clarify whether zero means a real grade, no observation, or a mixture of both, ideally with a data dictionary or source-system explanation.
4. Resolve ambiguous course-code mappings and verify credit values.
5. Choose the intended task:
   - **Retrospective GPA estimation:** estimate a GPA derived from grades already observed.
   - **Prospective GPA prediction:** use grades available up to a defined semester to predict a GPA measured later.
6. Lock the target and feature cutoff before training.

### After the target is approved

1. Finalize a reproducible preprocessing pipeline without destructive edits to the raw workbook.
2. Split data into training and test sets, with cross-validation on training data only.
3. Compare simple baselines with suitable regression models.
4. Evaluate using MAE, RMSE, and R², and inspect residuals and prediction errors.
5. Record experiment settings, random seeds, feature sets, zero policy, and results.
6. Update the report with actual model results only after the notebooks have been executed successfully.

## 11. Presentation-ready summary

We audited an anonymized academic dataset containing 1,656 student records and examined whether simple and credit-weighted course-grade averages aligned with the supplied GPA. The analysis focused on two candidate prediction cutoffs, after semesters 6 and 7, and tested two interpretations of zero-valued grades. Including zeros produced stronger correlations with the supplied GPA, while credit weighting did not consistently outperform a simple average in matched comparisons. However, the exact GPA formula, target timing, and meaning of zero still require confirmation. Therefore, the current results are descriptive diagnostics rather than machine-learning prediction results, and model training remains gated until the target is validated.

---

**Report status:** Descriptive analysis documented. Target validation pending. Machine-learning model results pending.
