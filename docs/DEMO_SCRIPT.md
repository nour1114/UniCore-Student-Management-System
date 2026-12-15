# UniCore Task 4 demo script

**Target duration:** 5 minutes  
**Business flow:** UC-07 — Enroll in Course

## Before the demo

From the repository root:

```bash
pip install -r requirements.txt
python backend/manage.py migrate
python backend/manage.py seed_demo
python backend/manage.py runserver 0.0.0.0:5000
```

Open http://localhost:5000. Keep a second terminal ready for the test command.

Demo account: `alex` / `demo1234` (synthetic data; local DEBUG mode only).

## Walkthrough

1. **Sign in.** Explain that the session identifies the student; the browser
   does not choose a student ID for enrollment.
2. **Browse courses.** Show an eligible course, one with a missing prerequisite,
   a full course and a course with registration closed.
3. **Enroll.** Enroll in an eligible course and show the confirmation.
4. **Verify the result.** Point out that the remaining seat count decreases and
   the course appears in the student's schedule.
5. **Show a rejection.** Try the same course again and show the duplicate
   enrollment message. Explain that the server prevents the duplicate.
6. **Show the API health check.** Open http://localhost:5000/api/health/ and
   explain that it checks both Django and the database connection.
7. **Show the tests.** Run `python backend/manage.py test enrollment`.
   Explain that GitHub Actions also runs the tests against SQLite and
   PostgreSQL; PostgreSQL is used for the row-locking/concurrency cases.
8. **Answer the operational questions.** Use the deployment, cost and
   monitoring sections in [Task 4 implementation notes](TASK_4_IMPLEMENTATION.md).

## Demo recovery

If the synthetic database has been changed during practice, run
`python backend/manage.py seed_demo` and refresh the page. The command is
designed to be repeatable; it does not reset every existing enrollment.
