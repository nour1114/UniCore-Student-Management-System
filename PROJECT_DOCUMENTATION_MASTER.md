# UniCore Student Management System — Project Documentation Master

**Status:** Project-wide master document. Both machine-learning research modules (GPA Prediction and Academic Early Warning Classification) are documented from executed experiments. Architecture/Integration details remain subject to final verification by their owner. Tuition Payment Prediction has been explicitly removed from project scope.

## 1. Overview
UniCore is a proposed single-university student management system bringing academic and administrative student services into one platform. Current prototypes/planned modules include student sign-in and dashboard, instructor dashboard, administrator/faculty portal, online course registration, tuition and fees, and academic progress/graduation tracking.

## 2. Problem and objectives
University services can be distributed across separate processes. UniCore aims to provide a coherent experience for students, instructors, and administrators, and explore predictive analytics for academic progress and early student-support outreach.

Objectives:
1. Organize academic and administrative services.
2. Support course registration, fee visibility, and academic progress tracking.
3. Provide role-appropriate views.
4. Explore GPA estimation/prediction from academic history (regression).
5. Explore Academic Early Warning classification to identify students who may be at risk of dropping out.
6. Connect modules through a coherent architecture.

## 3. User roles
| Role | Intended capabilities |
|---|---|
| Student | Dashboard, course registration, tuition/fees, academic progress |
| Instructor | Instructor-facing academic dashboard and relevant course/student information |
| Administrator/Faculty | Oversight and administration of relevant academic and administrative information |

Exact permissions and workflows must be confirmed by the architecture owner.

## 4. Feature inventory
| Feature | Known status |
|---|---|
| Sign-in | UI/prototype exists |
| Student dashboard | UI/prototype exists |
| Instructor dashboard | UI/prototype exists |
| Administrator/faculty portal | UI/prototype exists |
| Online course registration | UC-07 working Django/DRF demo + HTML prototype |
| Tuition and fees | UI/prototype exists |
| Academic progress/graduation tracker | UI/prototype exists |
| GPA Prediction | Exploratory regression experiments executed; target validation pending |
| Academic Early Warning | Verified six-model binary classification module executed end-to-end |
| Architecture/integration | Teammate-owned; final diagram and data flow pending |

Do not describe a prototype as a deployed or fully functional workflow without implementation evidence.

## 5. GPA Prediction
See [GPA Prediction Results](./machine-learning/gpa-prediction/RESULTS.md). Best CV-selected configuration: HistGradientBoosting, Semester 1–7 features, zeros retained; CV RMSE 0.1998, test MAE 0.1142, RMSE 0.1632, R² 0.9048. Target formula and measurement time remain unconfirmed, so the result is exploratory rather than validated prospective forecasting.

## 6. Academic Early Warning Classification
See [Academic Early Warning README](./machine-learning/academic-early-warning/README.md) and [Audit and Evaluation Summary](./machine-learning/academic-early-warning/reports/AUDIT_AND_EVALUATION_SUMMARY.md).

- **Objective & users:** Binary classification predicting `Dropout` (1) vs. `Not Dropout` (0, combining `Enrolled` and `Graduate`) to support human-reviewed outreach by academic advisors and student-support staff.
- **Dataset:** UCI *Predict Students' Dropout and Academic Success* (ID 697, DOI `10.24432/C5MC89`, CC BY 4.0) — 4,424 student records, 37 columns, 0 missing values, 0 duplicates (`Graduate`: 2,209; `Dropout`: 1,421; `Enrolled`: 794).
- **Features & preprocessing:** All 12 first- and second-semester curricular-unit performance variables are excluded, leaving 24 predictors (17 categorical, 7 numerical). Single stratified 80/20 split (`random_state=42`; 3,539 train / 885 test with 601 `Not Dropout` and 284 `Dropout`). Leakage-free scikit-learn pipelines fit median imputation + `StandardScaler` on numerical features and most-frequent imputation + `OneHotEncoder(handle_unknown="ignore")` on categorical features using training data only.
- **Models & verified test-set results (positive class = Dropout):**
  - **Logistic Regression** (`max_iter=2000, class_weight="balanced", random_state=42`): Accuracy 0.758, Precision 0.604, Recall **0.718**, F1 0.656, ROC-AUC 0.836 (TN 467, FP 134, FN 80, TP 204).
  - **Support Vector Machine (RBF)** (`kernel="rbf", C=1.0, class_weight="balanced", random_state=42`): Accuracy 0.783, Precision 0.650, Recall 0.701, F1 **0.675**, ROC-AUC **0.836** (TN 494, FP 107, FN 85, TP 199).
  - **Random Forest** (`n_estimators=300, max_depth=None, min_samples_leaf=2, class_weight="balanced", random_state=42`): Accuracy **0.786**, Precision 0.666, Recall 0.673, F1 0.669, ROC-AUC 0.835 (TN 505, FP 96, FN 93, TP 191).
  - **Decision Tree** (`max_depth=8, min_samples_split=10, class_weight="balanced", random_state=42`): Accuracy 0.749, Precision 0.601, Recall 0.651, F1 0.625, ROC-AUC 0.758 (TN 478, FP 123, FN 99, TP 185).
  - **K-Nearest Neighbors** (`n_neighbors=7, weights="distance"`): Accuracy 0.745, Precision **0.693**, Recall 0.366, F1 0.479, ROC-AUC 0.725 (TN 555, FP 46, FN 180, TP 104).
  - **Dummy (most frequent)** (`strategy="most_frequent"`): Accuracy 0.679, Precision 0.000, Recall 0.000, F1 0.000, ROC-AUC 0.500 (TN 601, FP 0, FN 284, TP 0).
- **Recommendation & feature-timing caveat:** Logistic Regression is the preliminary highest-recall choice (catching 204 of 284 dropouts, 80 FN, 134 FP); RBF SVM is a close alternative with fewer false alarms (107 FP) and highest F1 (0.675). Paired bootstrap comparisons show overlapping recall/F1 intervals among the top three models. Because `Debtor` and `Tuition fees up to date` may reflect post-enrollment status, a sensitivity check excluding both fields lowers ROC-AUC (LR 0.836 → 0.785; SVM 0.836 → 0.781; RF 0.835 → 0.773) and precision (~0.52–0.54) while recall remains ~0.71–0.72. Confirm field availability timing before calling the 24-feature run strictly enrollment-day.
- **Limitations:** Single Portuguese institution, single random split, untuned baseline hyperparameters, default threshold, and unaudited fairness across personal attributes. Educational research prototype only; must not be used for automated decisions.

## 7. Architecture and integration
**Awaiting teammate input.** Add approved architecture diagram, frontend/backend/database stack, APIs/interfaces, module boundaries, data flow, model input/output integration, authentication/authorization, deployment assumptions, and integration test evidence.

## 8. Data, privacy, and responsible use
The GPA dataset README describes anonymized student-level administrative records from an automotive engineering program in Vietnam, and the Academic Early Warning module uses the public CC BY 4.0 UCI dataset from a Portuguese higher-education institution. Preserve anonymization, restrict access to individual predictions, and document retention, security, consent/permissions, model limitations, and human review for consequential decisions.

## 9. Limitations and future work
- Confirm GPA target formula and measurement time; clarify zero-grade semantics.
- Confirm institutional availability timing of `Debtor` and `Tuition fees up to date` for Academic Early Warning.
- Validate both ML models across later cohorts and external institutions.
- Conduct fairness audits and threshold calibration with academic advisors before any operational pilot.
- Complete architecture/integration documentation and end-to-end usability testing.
- Add privacy, explainability, and model monitoring safeguards.

## 10. Team ownership
- GPA Prediction, Academic Early Warning Classification, project-wide documentation, and presentation coordination: Nour Elsayed Elsbaay (project lead).
- Architecture, integration, and data flow: assigned teammate.

Final documentation and slides should incorporate teammate results only after receiving and checking their evidence.
