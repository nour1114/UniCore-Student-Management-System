# UniCore project notes

## Course-enrollment demo

- The runnable app demonstrates the UC-07 course-enrollment flow from Task 3.
- Run the web preview with the configured application workflow.
- Demo records are synthetic; do not add real student, password, or payment data.
- The local demo uses SQLite. A published app requires PostgreSQL through `DATABASE_URL` and `SESSION_SECRET` in Replit Secrets.
- Set `DEBUG=false` in production. The demo assumes an authenticated student and does not implement real authentication.

## Commands

- Start locally: `python backend/manage.py runserver 0.0.0.0:5000`
- Apply schema: `python backend/manage.py migrate`
- Load sample data: `python backend/manage.py seed_demo`
- Run unit and API integration tests: `python backend/manage.py test enrollment`
- Check service and database: `GET /api/health/`

For setup, publishing, cost, and monitoring details, see `docs/TASK_4_IMPLEMENTATION.md`.
