# UniCore — Presentation Storyline

**Draft status:** GPA Prediction and Academic Early Warning metrics are populated from verified, executed experiments. Architecture and integration slides await verified teammate input. Tuition Payment Prediction has been removed from project scope.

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
Two separate research modules: **GPA Prediction** (regression) and **Academic Early Warning** (binary dropout-risk classification). Explain each target, intended user (students/advisors), and how results may support human-reviewed planning and outreach. Avoid implying automatic consequential decisions.

## Slide 7 — GPA dataset and EDA
1,656 anonymized student records; 57 columns in coded workbook; 50 course-grade columns across 8 semesters; GPA mean 2.399 and median 2.485; 3,118 zero-valued grade cells. Show GPA distribution and zero-frequency chart.

## Slide 8 — GPA methodology
Two cutoffs: semesters 1–6 (43 features) and 1–7 (48 features). Two zero policies: retain zeros or treat as missing and median-impute. 80/20 split, seed 42; 3-fold CV on training partition. Models: Dummy Mean, Linear Regression, Ridge, Random Forest, Gradient Boosting, HistGradientBoosting.

## Slide 9 — GPA results
CV-selected model: HistGradientBoosting, Semester 1–7 features, zeros retained. CV RMSE 0.1998; test MAE 0.1142; test RMSE 0.1632; test R² 0.9048. Add comparison and actual-vs-predicted visuals.

**Critical caveat:** GPA formula and measurement time are not confirmed. If the target is calculated from the same course grades, the model may reconstruct cumulative GPA rather than forecast a future outcome. Call these exploratory estimation results, not validated prospective prediction.

## Slide 10 — Academic Early Warning Classification
- **Problem & dataset:** Predict `Dropout` (1) vs. `Not Dropout` (0 = `Enrolled` + `Graduate`) using UCI Dataset ID 697 (4,424 records, 37 columns, CC BY 4.0). Exclude all 12 first- and second-semester curricular-unit performance variables, leaving 24 predictors (17 categorical, 7 numerical).
- **Split & preprocessing:** Stratified 80/20 split (`random_state=42`; 3,539 train / 885 test with 601 Not Dropout, 284 Dropout). Leakage-free pipelines (median imputation + StandardScaler for numeric; most-frequent imputation + OneHotEncoder for categorical, fitted on training data only).
- **Verified six-model results (test set, positive class = Dropout; TN/FP/FN/TP):**
  - Logistic Regression: Accuracy 0.758, Precision 0.604, Recall **0.718**, F1 0.656, ROC-AUC 0.836 (467 / 134 / 80 / 204)
  - SVM (RBF): Accuracy 0.783, Precision 0.650, Recall 0.701, F1 **0.675**, ROC-AUC **0.836** (494 / 107 / 85 / 199)
  - Random Forest: Accuracy **0.786**, Precision 0.666, Recall 0.673, F1 0.669, ROC-AUC 0.835 (505 / 96 / 93 / 191)
  - Decision Tree: Accuracy 0.749, Precision 0.601, Recall 0.651, F1 0.625, ROC-AUC 0.758 (478 / 123 / 99 / 185)
  - KNN (`n_neighbors=7, weights="distance"`): Accuracy 0.745, Precision **0.693**, Recall 0.366, F1 0.479, ROC-AUC 0.725 (555 / 46 / 180 / 104)
  - Dummy (most frequent): Accuracy 0.679, Precision 0.000, Recall 0.000, F1 0.000, ROC-AUC 0.500 (601 / 0 / 284 / 0)
- **Recommendation & caveats:** Logistic Regression is the preliminary highest-recall candidate (catches 204/284 dropouts, 80 missed, 134 false alarms); RBF SVM is a close alternative with fewer false alarms (107) and best F1 (0.675). Paired bootstrap (LR − RF: Recall +0.046 `[+0.000, +0.094]`, Precision -0.062 `[-0.105, -0.021]`, F1 -0.013 `[-0.049, +0.026]`) shows overlapping F1 intervals. Sensitivity check excluding `Debtor` and `Tuition fees up to date` drops ROC-AUC to ~0.781–0.785 while keeping recall ~0.71–0.72 — confirm field timing before describing the full feature set as strictly enrollment-day. Show metric comparison, confusion matrices, and ROC curve plots from `reports/`.

## Slide 11 — Integration and user journey
**Awaiting Shahd's verified input.** Show the user journey and how approved ML outputs connect to platform workflows.

## Slide 12 — Limitations and future work
Confirm GPA target definitions/timing and zero semantics; confirm institutional timing of `Debtor` and `Tuition fees up to date` for Early Warning; validate across later cohorts and institutions; audit fairness and calibrate thresholds with advisors; finish integration and end-to-end testing; strengthen privacy and explainability.

## Slide 13 — Conclusion and Q&A
Summarize UniCore's unified-service goal, the exploratory GPA findings, and the verified Academic Early Warning prototype. Close with Q&A.
