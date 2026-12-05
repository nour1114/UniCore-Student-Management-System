# UniCore | Student Management System

> Academic Software Engineering project | Work in Progress

UniCore is a proposed web-based Student Management System for a single university. It aims to centralize academic and administrative workflows for students, instructors, and administrators.

## Current project materials
- Project presentation, business requirements, and initial UI concepts: [`docs/UniCore_SRE_Presentation.pdf`](docs/UniCore_SRE_Presentation.pdf)
- Requirements Engineering deliverables: [`docs/requirements/Requirements_Engineering.pdf`](docs/requirements/Requirements_Engineering.pdf)
- Software Architecture Task 3: [`docs/architecture/Software_Architecture_Task3.pdf`](docs/architecture/Software_Architecture_Task3.pdf)
- Extracted screen mockups: [`design/ui-screens/`](design/ui-screens/)

## Planned system scope
- Student profiles and academic records
- Course catalog and course enrollment
- Attendance and grade management
- GPA, schedules, and transcripts
- Tuition fees and payment-status tracking
- Administrative dashboards and reports

## Proposed technical direction
- Frontend: responsive web application; framework not selected yet
- Backend: Python; Django/DRF preferred candidate, FastAPI also under evaluation
- Database: PostgreSQL proposed
- Communication: HTTPS/REST API
- External payment verification: planned; provider not selected

These are planning decisions, not a claim that the application has already been implemented.

## Repository structure
- `docs/` – project presentation, requirements, and architecture documentation
- `design/ui-screens/` – initial UI screen mockups grouped by user experience area
- `frontend/` – frontend implementation (not started)
- `backend/` – backend implementation (not started)
- `database/` – database design and migrations (not started)
- `tests/` – automated tests (not started)

## UI design note
The PNG screen previews in `design/ui-screens/` are crops taken from the initial UI-design slides in the project presentation. They are provided for convenient viewing; the complete original presentation is retained in `docs/`. Illustrative sample data in the mockups is not real student data.

## Team
- Nour Elsayed Elsbaay
- Malak Mohamed Sorour
- Shahd Fathy Mahmoud

## Development status
The repository currently contains academic documentation, requirements, architecture planning, and initial UI concepts. Backend APIs, frontend implementation, database integration, and end-to-end tests are not yet included.

## Safety and privacy
This is an academic prototype. Do not commit real student records, passwords, API keys, payment credentials, or other confidential information.
