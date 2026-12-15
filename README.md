# UniCore — Student Management System

UniCore is a single-university Student Management System course project. The
repository brings together requirements and architecture deliverables, UI
prototypes, a working Django course-enrollment demo, and separate machine
learning research modules.

> **Project status:** the UC-07 course-enrollment flow is implemented as the
> Task 4 demo. Other portal screens and ML modules are separate prototypes or
> research work; they are not all integrated into one production system.

## Start here

- [Task 4 implementation](docs/TASK_4_IMPLEMENTATION.md): implementation,
  tests, deployment, running costs and monitoring.
- [Demo walkthrough](docs/DEMO_SCRIPT.md): a five-minute presentation flow.
- [Project documentation index](docs/README.md): course PDFs and design docs.
- [Automated tests](tests/README.md): how to run and understand the test suite.

## Quick start

Requirements: Python 3.12 or newer.

```bash
pip install -r requirements.txt
python backend/manage.py migrate
python backend/manage.py seed_demo
python backend/manage.py runserver 0.0.0.0:5000
```

Open http://localhost:5000.

Local demo student: `alex` / `demo1234`. The demo uses fictional records.
Demo sign-in is available only with `DEBUG=true`. Never use these credentials
or seeded data in a real deployment.

Run tests:

```bash
python backend/manage.py test enrollment
```

## Repository map

| Area | Location | Purpose |
|---|---|---|
| Django backend | `backend/` | REST API, authentication, enrollment rules, portal endpoints and models |
| Browser frontend | `frontend/` | Responsive HTML/CSS/JavaScript app served by Django |
| Course documentation | `docs/` | Requirements, Task 3 architecture and Task 4 implementation |
| UI/UX | `design/` | Screen references, HTML prototypes and design system |
| Database notes | `database/` | Database planning documentation |
| GPA prediction | `machine-learning/gpa-prediction/` | Separate regression research and experiments |
| Academic early warning | `machine-learning/academic-early-warning/` | Separate classification, evaluation and fairness research |
| GPA demo site | `gpa-demo/` | Static presentation of GPA baseline experiments |

## Implemented Task 4 flow

**UC-07 — Enroll in Course**

The signed-in student browses the course catalog, sees prerequisite and
registration eligibility, enrolls in an available course, and sees the updated
schedule and seat count. The backend enforces business rules and protects the
seat update and enrollment insert with a database transaction.

The browser frontend and Django REST API are served from the same application.
SQLite is used locally; PostgreSQL is used for hosted deployment and the
concurrency-test job. See the [Task 4 notes](docs/TASK_4_IMPLEMENTATION.md).

## Machine learning work

The two ML modules are independent research deliverables, not APIs used by the
course-enrollment demo:

- [GPA Prediction](machine-learning/gpa-prediction/README.md)
- [Academic Early Warning](machine-learning/academic-early-warning/README.md)

Each module has its own documentation, data notes and experiment artifacts.
Refer to its README for scope, methodology and limitations.

## Original course deliverables

- [Requirements Engineering](docs/requirements/Requirements_Engineering.pdf)
- [Software Architecture Task 3](docs/architecture/Software_Architecture_Task3.pdf)
- [Project presentation](docs/presentation/UniCore_SRE_Presentation.pdf)

## Team

- Nour Elsayed Elsbaay
- Malak Mohamed Sorour
- Shahd Fathy Mahmoud

## Privacy and safety

Do not commit real student records, credentials, API keys, payment information
or other confidential data. The application is an educational prototype and
must undergo security, privacy, backup and operational reviews before any
real-world student information is used.
