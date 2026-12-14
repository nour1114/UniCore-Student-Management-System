# Backend

The backend implements the Task 3 UC-07 course-enrollment flow with Django and Django REST Framework.

From the repository root:

```sh
python backend/manage.py migrate
python backend/manage.py seed_demo
python backend/manage.py runserver 0.0.0.0:5000
```

The local demo uses SQLite. Set `DATABASE_URL` to use PostgreSQL. Set `SESSION_SECRET` and `DEBUG=false` for a production configuration; production settings fail explicitly if either the secret or database URL is missing.

Student portal accounts use Django's session authentication. Create each student's
login in Django admin, then link that account to the matching student record in
the Students page before sharing the account credentials with the student.
Course, schedule, and enrollment APIs require that linked account. The browser
never selects which student record an API request uses.

API routes and the Task 4 publishing, cost, and monitoring answers are documented in [Task 4 implementation notes](../docs/TASK_4_IMPLEMENTATION.md).
