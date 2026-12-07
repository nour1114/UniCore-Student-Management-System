# GPA Prediction - Dataset Research

**Status:** Initial research / dataset not selected yet  
**Last updated:** 2026-12-07  
**Owner:** Nour Elsayed

## 1. Prediction objective

The GPA module is intended to estimate a student's **future semester GPA** using only information that would be available before that semester's final results are known.

This is preferable to predicting a GPA value from features that already contain the same semester's final grades. The final target definition must be aligned with the columns and time structure available in the selected dataset.

### Proposed prediction setup

- **Problem type:** Regression
- **Target:** GPA for a future semester (provisional; confirm after inspecting dataset schema)
- **Prediction point:** Before the target semester's final grades are released
- **Evaluation:** MAE, RMSE, and R²
- **Leakage rule:** Exclude target-semester grades, target cumulative GPA, academic standing derived from target results, and any post-outcome fields from input features.

## 2. Candidate datasets

| Dataset | Relevance | Size / structure | License | Main limitation |
|---|---|---|---|---|
| [Mendeley - Higher Education Academic Performance](https://data.mendeley.com/datasets/66m55bj4zp/2) | Higher-education records; course grades, cumulative performance indicators, scholarships, academic status | 1,656 student records, 56 variables | CC BY 4.0 | Description says records are synthesized from academic administrative data. Need inspect actual columns and confirm a valid time-based future-GPA target. |
| [Hugging Face - Student Grades & Enrollment](https://huggingface.co/datasets/mindweave/student-grades-enrollment) | University students, enrollments, courses, semesters and grades | Free sample: 500 students, 2,000 enrollments, 6 semesters; full version is 4,200 students and 34,314 enrollments | CC BY-NC 4.0 | Synthetic data; full dataset is paid. Check whether the free sample contains enough repeated student-semester history for a robust experiment. |
| [UCI - Student Performance](https://archive.ics.uci.edu/dataset/320/student-performance) | Well-documented academic performance dataset with prior-period grades and a final-grade target | School-level records, not university GPA | Check repository terms before reuse | Not a direct fit for UniCore because it concerns secondary-school subject grades rather than university GPA. Could be a fallback for demonstrating a regression workflow only. |

## 3. Initial assessment

The Mendeley dataset is the first candidate to inspect because it is higher-education focused, has a stated CC BY 4.0 license, and includes cumulative academic performance variables.

The Hugging Face dataset is a useful alternative because it explicitly includes multiple semesters and enrollment records. However, the free sample is smaller and its license is non-commercial (CC BY-NC 4.0), so usage conditions must be respected.

The UCI dataset is not recommended as the primary dataset because its target is a school subject's final grade, not a university student's GPA.

**No dataset is approved for modeling yet.** Selection depends on inspecting the downloadable files, column definitions, missing values, student identifiers, semester ordering, and whether a future GPA target can be constructed without leakage.

## 4. Dataset validation checklist

- [ ] Download the candidate files and record their source/version.
- [ ] Inspect all tables, columns, data types, and row counts.
- [ ] Identify a stable student identifier.
- [ ] Identify semester/term ordering for each student.
- [ ] Confirm whether GPA is present or can be calculated consistently from grades and credit hours.
- [ ] Confirm that each student has enough historical and future semester records.
- [ ] Check missing values, duplicates, invalid grades, and outliers.
- [ ] Define the prediction cutoff and target semester.
- [ ] Remove all target-period and post-target information from features.
- [ ] Split data in a way that respects time and avoids student-level leakage.
- [ ] Record the dataset license and clearly disclose synthetic or simulated data.

## 5. Planned modeling workflow

1. Data loading and schema inspection
2. Data quality checks
3. Exploratory Data Analysis (EDA)
4. Target construction: historical records -> next-semester GPA
5. Preprocessing and feature engineering
6. Baseline: DummyRegressor
7. Candidate regressors: Linear Regression, Decision Tree, Random Forest, and Gradient Boosting
8. Evaluation using MAE, RMSE, and R²
9. Error analysis and model comparison
10. Save the selected model and document limitations

## 6. Research sources

- Mendeley Data: https://data.mendeley.com/datasets/66m55bj4zp/2
- Hugging Face: https://huggingface.co/datasets/mindweave/student-grades-enrollment
- UCI Machine Learning Repository: https://archive.ics.uci.edu/dataset/320/student-performance

## 7. Decision log

| Date | Decision | Reason |
|---|---|---|
| 2026-12-07 | Keep dataset selection open | Need inspect schemas and verify that a leakage-free future-GPA target can be constructed. |
