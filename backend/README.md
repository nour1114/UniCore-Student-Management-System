# Django backend

The backend implements the selected Task 3 business flow, **UC-07: Enroll in
Course**, using Django and Django REST Framework.

## Run locally

From the repository root:

```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python backend/manage.py migrate
python backend/manage.py seed_demo
python backend/manage.py runserver 0.0.0.0:5000
```

Open http://localhost:5000. Demo records are fictional. The seeded student
account is `alex` with password `demo1234`; instructor and administrator
accounts are also seeded. Demo sign-in is available only while `DEBUG=true`.

## Database

- Local development defaults to SQLite.
- Set `DATABASE_URL` to use PostgreSQL.
- Hosted deployments must use a persistent database. Do not use a local SQLite
  file on an ephemeral application filesystem.

## Authentication

The browser uses Django session authentication and CSRF protection. Student
endpoints derive the student profile from the authenticated account rather
than trusting a student ID supplied by the browser. Staff endpoints enforce
their assigned role.

For a real institution, provision accounts securely, enable password
validators and login rate limiting, configure backups and retention, and
complete a security/privacy review before using real student data.

See [Task 4 implementation notes](../docs/TASK_4_IMPLEMENTATION.md) for API
routes, deployment, cost and monitoring.
