# UniCore | Student Management System

> Academic Software Engineering project | Work in Progress

UniCore is a proposed web-based Student Management System for a single university, intended to centralize academic and administrative workflows for students, instructors, and administrators.

## Project documentation
- [Project presentation and initial UI overview](docs/presentation/UniCore_SRE_Presentation.pdf)
- [Requirements Engineering deliverables](docs/requirements/Requirements_Engineering.pdf)
- [Software Architecture Task 3](docs/architecture/Software_Architecture_Task3.pdf)

## Initial UI designs
- [Sign In](design/screens/sign-in.png) Ã‚| [HTML](design/prototypes/sign-in.html)
- [Student Dashboard](design/screens/student-dashboard.png) Ã‚| [HTML](design/prototypes/student-dashboard.html)
- [Online Course Registration](design/screens/online-course-registration.png) Ã‚| [HTML](design/prototypes/online-course-registration.html)
- [Instructor Dashboard](design/screens/instructor-dashboard.png) Ã‚| [HTML](design/prototypes/instructor-dashboard.html)
- [Administrator & Faculty Portal](design/screens/administrator-faculty-portal.png) Ã‚| [HTML](design/prototypes/administrator-faculty-portal.html)
- [Tuition & Fees](design/screens/tuition-and-fees.png) Ã‚| [HTML](design/prototypes/tuition-and-fees.html)
- [Academic Progress & Graduation Tracker](design/screens/academic-progress-graduation-tracker.png) Ã‚| [HTML](design/prototypes/academic-progress-graduation-tracker.html)

See [design documentation](design/README.md) and the [shared design system](design/system/UniCore-Design-System.md).

## Planned scope
Student profiles and academic records, course catalog and enrollment, attendance and grades, GPA and schedules, tuition and payment-status tracking, administrative dashboards and reports.

## Proposed technical direction
- **Frontend:** Responsive web application; framework not selected.
- **Backend:** Python; Django/DRF preferred candidate, FastAPI also under evaluation.
- **Database:** PostgreSQL proposed.
- **Communication:** HTTPS/REST API.

These are planning decisions, not a claim that the application has already been implemented.

## Repository structure
```text
docs/              Project presentation, requirements, architecture
design/            Screen previews, HTML prototypes, shared design system
backend/           Django/DRF backend for the UC-07 course-enrollment demo
frontend/          Browser interface for the UC-07 course-enrollment demo
database/          Planned schema and database documentation
machine-learning/  Separate ML research modules (GPA Prediction & Academic Early Warning)
tests/             Automated tests
```

## Machine learning modules
UniCore includes two separate, standalone machine-learning research modules (neither is integrated into the web application):

1. **GPA Prediction (`machine-learning/gpa-prediction/`):** Exploratory regression module predicting student GPA from course-grade history. See [GPA Prediction Results](machine-learning/gpa-prediction/RESULTS.md).
2. **Academic Early Warning (`machine-learning/academic-early-warning/`):** Verified binary classification module predicting `Dropout` (1) vs. `Not Dropout` (0, combining `Enrolled` and `Graduate`) so advisors can offer early, human-reviewed support.
   - **Dataset:** UCI *Predict Students' Dropout and Academic Success* (ID 697, CC BY 4.0) — 4,424 student records, 37 columns; 12 first- and second-semester curricular-unit performance columns are excluded, leaving 24 predictors (17 categorical, 7 numerical).
   - **Preprocessing & split:** Single stratified 80/20 split (`random_state=42`; 3,539 train / 885 test with 284 `Dropout` and 601 `Not Dropout`). Median imputation + `StandardScaler` for numerical features and most-frequent imputation + `OneHotEncoder(handle_unknown="ignore")` for categorical features, fitted inside scikit-learn pipelines on training data only.
   - **Models & verified test-set results (positive class = Dropout):**
     - Logistic Regression: Accuracy 0.758, Precision 0.604, Recall **0.718**, F1 0.656, ROC-AUC 0.836 (TN 467, FP 134, FN 80, TP 204)
     - Support Vector Machine (RBF): Accuracy 0.783, Precision 0.650, Recall 0.701, F1 **0.675**, ROC-AUC **0.836** (TN 494, FP 107, FN 85, TP 199)
     - Random Forest: Accuracy **0.786**, Precision 0.666, Recall 0.673, F1 0.669, ROC-AUC 0.835 (TN 505, FP 96, FN 93, TP 191)
     - Decision Tree: Accuracy 0.749, Precision 0.601, Recall 0.651, F1 0.625, ROC-AUC 0.758 (TN 478, FP 123, FN 99, TP 185)
     - K-Nearest Neighbors: Accuracy 0.745, Precision **0.693**, Recall 0.366, F1 0.479, ROC-AUC 0.725 (TN 555, FP 46, FN 180, TP 104)
     - Dummy (most frequent): Accuracy 0.679, Precision 0.000, Recall 0.000, F1 0.000, ROC-AUC 0.500 (TN 601, FP 0, FN 284, TP 0)
   - **Recommendation & caveats:** Logistic Regression is the preliminary highest-recall candidate (204 of 284 dropouts flagged; RBF SVM is a close alternative with fewer false alarms). The recording timing of `Debtor` and `Tuition fees up to date` is unconfirmed (removing them lowers ROC-AUC from ~0.836 to ~0.781–0.785 in sensitivity testing), so do not treat the 24-feature setup as strictly enrollment-day without institutional confirmation. This is an educational prototype from one Portuguese institution and is not validated for automated student decisions. See the [Academic Early Warning README](machine-learning/academic-early-warning/README.md) and [Audit Summary](machine-learning/academic-early-warning/reports/AUDIT_AND_EVALUATION_SUMMARY.md).

## Team
- Nour Elsayed Elsbaay
- Malak Mohamed Sorour
- Shahd Fathy Mahmoud

## Course-enrollment demo
The repository includes a working UC-07 course-enrollment demonstration. It uses a Django REST API, a responsive browser interface, and synthetic sample data. See [Task 4 implementation notes](docs/TASK_4_IMPLEMENTATION.md) for setup, test, publishing, cost, and monitoring details.

The other interfaces and machine-learning work remain prototypes or research modules; they are not integrated into this demo.

## Safety and privacy
Do not commit real student records, passwords, API keys, payment credentials, or other confidential information.
