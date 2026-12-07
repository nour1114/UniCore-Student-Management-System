# UniCore Student Management System — Project Documentation Master

**Status:** Project-wide master draft. GPA Prediction experiments are documented. Tuition Payment Prediction and Architecture/Integration require verified input from their owners.

## 1. Overview
UniCore is a proposed single-university student management system bringing academic and administrative student services into one platform. Current prototypes/planned modules include student sign-in and dashboard, instructor dashboard, administrator/faculty portal, online course registration, tuition and fees, and academic progress/graduation tracking.

## 2. Problem and objectives
University services can be distributed across separate processes. UniCore aims to provide a coherent experience for students, instructors, and administrators, and explore predictive analytics for academic and financial planning.

Objectives:
1. Organize academic and administrative services.
2. Support course registration, fee visibility, and academic progress tracking.
3. Provide role-appropriate views.
4. Explore GPA estimation/prediction from academic history.
5. Explore tuition payment prediction.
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
| Online course registration | UI/prototype exists |
| Tuition and fees | UI/prototype exists |
| Academic progress/graduation tracker | UI/prototype exists |
| GPA Prediction | Exploratory regression experiments executed; target validation pending |
| Tuition Payment Prediction | Teammate-owned; results pending |
| Architecture/integration | Teammate-owned; final diagram and data flow pending |

Do not describe a prototype as a deployed or fully functional workflow without implementation evidence.

## 5. GPA Prediction
See [GPA Prediction Results](./machine-learning/gpa-prediction/RESULTS.md). Best CV-selected configuration: HistGradientBoosting, Semester 1–7 features, zeros retained; CV RMSE 0.1998, test MAE 0.1142, RMSE 0.1632, R² 0.9048. Target formula and measurement time remain unconfirmed, so the result is exploratory rather than validated prospective forecasting.

## 6. Tuition Payment Prediction
**Awaiting teammate input.** Add dataset/source, target and prediction timing, EDA, preprocessing, models, validation, metrics, selected model, limitations, and responsible-use notes. Do not invent results.

## 7. Architecture and integration
**Awaiting teammate input.** Add approved architecture diagram, frontend/backend/database stack, APIs/interfaces, module boundaries, data flow, model input/output integration, authentication/authorization, deployment assumptions, and integration test evidence. Backend/frontend choices are not confirmed in current project context.

## 8. Data, privacy, and responsible use
The GPA dataset README describes anonymized student-level administrative records from an automotive engineering program in Vietnam. Preserve anonymization, restrict access to individual predictions, and document retention, security, consent/permissions, model limitations, and human review for consequential decisions.

## 9. Limitations and future work
- Confirm GPA target formula and measurement time.
- Clarify zero-grade semantics.
- Validate models across cohorts or later time periods.
- Complete Tuition Payment Prediction evidence.
- Complete architecture/integration documentation.
- Test end-to-end workflows and usability.
- Add privacy, explainability, and model monitoring safeguards.

## 10. Team ownership
- GPA Prediction, project-wide documentation, and presentation coordination: project lead.
- Tuition Payment Prediction: assigned teammate.
- Architecture, integration, and data flow: assigned teammate.

Final documentation and slides should incorporate teammate results only after receiving and checking their evidence.
