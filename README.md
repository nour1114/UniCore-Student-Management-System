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
docs/       Project presentation, requirements, architecture
design/     Screen previews, HTML prototypes, shared design system
backend/    Planned backend implementation
frontend/   Planned frontend implementation
database/   Planned schema and database documentation
tests/      Planned automated tests
```

## Team
- Nour Elsayed Elsbaay
- Malak Mohamed Sorour
- Shahd Fathy Mahmoud

## Course-enrollment demo
The repository includes a working UC-07 course-enrollment demonstration. It uses a Django REST API, a responsive browser interface, and synthetic sample data. See [Task 4 implementation notes](docs/TASK_4_IMPLEMENTATION.md) for setup, test, publishing, cost, and monitoring details.

The other interfaces and machine-learning work remain prototypes or research modules; they are not integrated into this demo.

## Safety and privacy
Do not commit real student records, passwords, API keys, payment credentials, or other confidential information.
