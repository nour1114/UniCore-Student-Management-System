# GPA Prediction — Executed Experimental Report

**Status:** Exploratory regression experiments executed. The target formula, target measurement time, and zero semantics remain unconfirmed.

## Objective and task framing
Estimate the supplied `GPA` field from course grades available through Semester 6 or Semester 7. Until the target timing is confirmed, these results are retrospective estimates against the provided GPA column, not validated future-GPA forecasts.

## Dataset audit and EDA
Source: Mendeley Data, *Dataset on determinants of cumulative academic performance and academic status in higher education*, DOI [10.17632/66m55bj4zp.2](https://doi.org/10.17632/66m55bj4zp.2).

| Item | Finding |
|---|---:|
| Student records | 1,656 |
| Coded workbook columns | 57 |
| Course-grade columns | 50 |
| Missing GPA values | 0 |
| GPA mean / median | 2.3992 / 2.4850 |
| GPA standard deviation | 0.5096 |
| GPA min / max | 0 / 3.4808 |
| GPA = 0 records | 17 |
| Exact duplicate rows | 1 |
| Missing course-grade cells | 0 |
| Zero-valued grade cells | 3,118 |
| Positive grade cells | 91,682 |

The README describes 56 variables, but the coded workbook contains 57 columns. The dataset is described as anonymized administrative data from an automotive engineering program in Vietnam. `DisciplineForm` has 1,577 missing values and `DisciplineTypeName` has 1,517; neither was used as a predictor.

The GPA target has no missing values. Seventeen records have GPA=0 but also contain positive course grades. Course-grade zeros are ambiguous: supplementary documentation indicates that zero can mean either a real grade or no comparable observation. Therefore two policies were tested rather than silently choosing one.

Top Pearson correlations with GPA among course grades:
| Course | r |
|---|---:|
| SM_AEE_2 | 0.4471 |
| FE_ET_2 | 0.4013 |
| GE_AM2_2 | 0.4004 |
| FE_MS_2 | 0.3942 |
| GE_NDSE_1 | 0.3474 |
| FE_TM_1 | 0.3457 |
| GE_P1_1 | 0.3426 |
| GE_AM1_1 | 0.3383 |
| FE_CAD_5 | 0.3231 |
| PI_APE_6 | 0.3207 |

## Feature sets and preprocessing
- After Semester 6: 43 course-grade features.
- After Semester 7: 48 course-grade features.
- Scenario A: retain zeros as numeric grades.
- Scenario B: convert zeros to missing, then median-impute inside the modeling pipeline.
- Train/test split: 80/20, random_state=42 (1,324 train, 332 test).
- 3-fold shuffled K-fold CV on the training partition only.
- Imputation and scaling (where needed) are fit within pipelines.

## Regression models
Dummy Mean, Linear Regression, Ridge, Random Forest, Gradient Boosting, HistGradientBoosting.

## Best model by CV RMSE in each scenario

| Cutoff | Zero policy | Selected model | CV RMSE | Test MAE | Test RMSE | Test R² |
|---|---|---|---:|---:|---:|---:|
| After S6 | Keep zero | HistGradientBoosting | 0.2005 | 0.1150 | 0.1638 | 0.9040 |
| After S6 | Zero as missing | HistGradientBoosting | 0.2099 | 0.1215 | 0.1728 | 0.8933 |
| After S7 | Keep zero | HistGradientBoosting | 0.1998 | 0.1142 | 0.1632 | 0.9048 |
| After S7 | Zero as missing | HistGradientBoosting | 0.2066 | 0.1189 | 0.1693 | 0.8975 |

### Model comparison: After Semester 7, zeros retained

| Model | CV RMSE | Test MAE | Test RMSE | Test R² |
|---|---:|---:|---:|---:|
| HistGradientBoosting | 0.1998 | 0.1142 | 0.1632 | 0.9048 |
| Random Forest | 0.2027 | 0.1124 | 0.1627 | 0.9053 |
| Gradient Boosting | 0.2805 | 0.1493 | 0.2699 | 0.7395 |
| Ridge | 0.3018 | 0.2025 | 0.3173 | 0.6399 |
| Linear Regression | 0.3019 | 0.2026 | 0.3173 | 0.6399 |
| Dummy Mean | 0.5032 | 0.3406 | 0.5292 | -0.0014 |

HistGradientBoosting is selected for the main S7/keep-zero scenario because it has the best CV RMSE. Random Forest has marginally better held-out test metrics, but the test set should not be used to select the model.

## Feature importance
Permutation importance on the held-out test partition for the selected S7/keep-zero HistGradientBoosting model ranked these features highest: FE_CAD_5, PI_APE_6, SM_AEE_2, GE_AM1_1, FL_E1_1, FE_MS_2, GE_P1_1, PI_AEE_5, GE_GP_4, and FL_ESP_6. Importance is associational, not causal; correlated grades can share importance.

## Interpretation and validity warning
Test R² is around 0.89–0.91 in the stronger scenarios. This is promising but may partly reflect reconstruction of a cumulative GPA from course grades that were themselves used to calculate it. The supplied workbook/README do not confirm the GPA formula or the time at which GPA was recorded. Do not claim validated future-GPA prediction until the target is confirmed to occur after the feature cutoff. If the target includes the same course grades, this is GPA estimation/reconstruction, not a prospective forecast.

## Conclusion
The strongest cross-validation configuration is HistGradientBoosting using 48 course features through Semester 7 with zeros retained: CV RMSE 0.1998; test MAE 0.1142; test RMSE 0.1632; test R² 0.9048. The zero policy and target timing remain open research decisions. Validate both before presenting this as a production or future-prediction model.

## Reproducibility outputs
- `src/run_gpa_experiments.py`
- `results/model_comparison.csv`
- `results/eda_summary.json`
- `results/course_grade_correlations.csv`
- `results/test_predictions_all_models.csv`
- `results/permutation_importance_best_scenario.csv`
- Figures: GPA distribution, semester zero frequency, actual-vs-predicted, residuals, permutation importance.
