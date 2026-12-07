# UniCore — Presentation Storyline

**Draft status:** GPA metrics are populated from executed experiments. Tuition Payment Prediction and architecture slides await verified teammate input.

## Slide 1 — Title
UniCore: Student Management System. Team members, course, supervisor, date.

## Slide 2 — Problem
University services can be distributed across separate processes. Students may need multiple touchpoints for registration, fees, and academic progress. Avoid unsupported quantitative claims.

## Slide 3 — Solution
Introduce UniCore as one platform with role-based experiences for Students, Instructors, and Administrators/Faculty.

## Slide 4 — Main modules
Student dashboard; instructor dashboard; administrator/faculty portal; online course registration; tuition and fees; academic progress and graduation tracking. Use actual prototype screenshots and label prototype status accurately.

## Slide 5 — Architecture and data flow
**Awaiting Shahd's verified input.** Insert approved architecture diagram, selected stack, database, APIs, module boundaries, and data flow. Do not guess technologies.

## Slide 6 — Machine-learning overview
GPA Prediction and Tuition Payment Prediction. Explain each target, intended user, and how results may support planning. Avoid implying automatic consequential decisions.

## Slide 7 — GPA dataset and EDA
1,656 anonymized student records; 57 columns in coded workbook; 50 course-grade columns across 8 semesters; GPA mean 2.399 and median 2.485; 3,118 zero-valued grade cells. Show GPA distribution and zero-frequency chart.

## Slide 8 — GPA methodology
Two cutoffs: semesters 1–6 (43 features) and 1–7 (48 features). Two zero policies: retain zeros or treat as missing and median-impute. 80/20 split, seed 42; 3-fold CV on training partition. Models: Dummy Mean, Linear Regression, Ridge, Random Forest, Gradient Boosting, HistGradientBoosting.

## Slide 9 — GPA results
CV-selected model: HistGradientBoosting, Semester 1–7 features, zeros retained. CV RMSE 0.1998; test MAE 0.1142; test RMSE 0.1632; test R² 0.9048. Add comparison and actual-vs-predicted visuals.

**Critical caveat:** GPA formula and measurement time are not confirmed. If the target is calculated from the same course grades, the model may reconstruct cumulative GPA rather than forecast a future outcome. Call these exploratory estimation results, not validated prospective prediction.

## Slide 10 — Tuition Payment Prediction
**Awaiting Malak's verified input.** Add dataset, target, EDA, preprocessing, models, validation, metrics, selected model, limitations, and visuals. Never display placeholder metrics as real results.

## Slide 11 — Integration and user journey
**Awaiting Shahd's verified input.** Show the user journey and how approved ML outputs connect to platform workflows.

## Slide 12 — Limitations and future work
Confirm target definitions and timing; clarify zero semantics; validate across cohorts/time; finish integration and end-to-end testing; strengthen privacy and explainability.

## Slide 13 — Conclusion and Q&A
Summarize UniCore's unified-service goal and the exploratory GPA findings. Close with Q&A.
