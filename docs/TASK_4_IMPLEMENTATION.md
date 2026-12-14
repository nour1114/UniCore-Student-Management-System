# Task 4 — UC-07 Course Enrollment

## Implemented flow

The demo connects a responsive course catalog to a Django REST API. It checks registration status, prerequisites, duplicate enrollment, and seat availability. A successful enrollment creates a record, decrements one seat, and refreshes the student's schedule. The seat update and enrollment insert run in one database transaction; a failed insert rolls the seat update back. A database uniqueness constraint also prevents duplicate enrollments.

The repository's Task 3 selects UC-07 (Enroll in Course). The seeded student and courses are fictional. The demo assumes the student is already authenticated; it does not implement production login or authorization.

## Run and test

From the repository root:

```sh
python backend/manage.py migrate
python backend/manage.py seed_demo
python backend/manage.py runserver 0.0.0.0:5000
```

Run unit and API integration tests:

```sh
python backend/manage.py test enrollment
```

Useful API routes:

| Method | Route | Purpose |
|---|---|---|
| GET | `/api/demo-student/` | Load the seeded demo identity |
| GET | `/api/courses/?student_id=1` | Browse courses and eligibility |
| GET | `/api/schedule/?student_id=1` | Read the updated schedule |
| POST | `/api/enrollments/` | Enroll with JSON `student_id` and `course_id` |
| GET | `/api/health/` | Check app and database availability |

## Task 4 questions

### What is needed to publish it?

1. Choose the publishing geography before the first publish; Replit documents that this choice cannot be changed afterward.
2. Use an Autoscale deployment for this request-driven web application.
3. Provision PostgreSQL and set `DATABASE_URL`; the demo uses SQLite only for local development. Autoscale instances need a persistent database rather than a local SQLite file.
4. Keep `DEBUG=false` and provide `SESSION_SECRET` through Replit Secrets. Set `ALLOWED_HOSTS` to the published hostname if the default Replit host list is not sufficient.
5. Build static assets with `python backend/manage.py collectstatic --noinput`, then start with `python backend/manage.py migrate --noinput && gunicorn --chdir backend --bind 0.0.0.0:5000 unicore_backend.wsgi:application`.
6. Load `seed_demo` only for a demo environment; do not copy synthetic seed records into a real student system.
7. Before any real student use, implement authentication and authorization, privacy controls, operational backups, and a review of security and data-retention requirements. This demonstration is not production-ready for real student data.

### What are the expected costs?

Replit's published Autoscale pricing is usage-based rather than a single fixed monthly total. The current pricing documentation lists a $2 monthly base fee, $0.60 per million compute units, and $0.40 per million requests; outbound data transfer is also usage-based. Autoscale can scale to zero while idle. Actual cost depends on CPU/RAM time, requests, data transfer, and deployment configuration.

Production PostgreSQL is billed separately. The current database pricing documentation lists $0.16 per active compute hour and $0.35 per GiB-month of storage; compute becomes inactive after five minutes without database requests. For scale, 10 active database-compute hours plus 1 GiB of storage would be about $1.95 for database usage, before the app's deployment charges and any applicable plan charges. This is an illustration, not a quote.

Prices can change. Check [Publishing costs](https://docs.replit.com/billing/deployment-pricing) and [Publishing and Database Billing](https://docs.replit.com/billing/about-usage-based-billing) before publishing.

### How should it be monitored?

- Use Replit's Monitoring tool after publishing for uptime, request volume, status codes, latency, CPU/memory use, and deployment logs.
- Configure uptime alerts; Replit documents that scheduled uptime checks and email alerts require a paid plan.
- Check `/api/health/` for app-to-database availability and inspect application logs for enrollment transaction failures.
- Review registration rejection rates and database capacity during registration peaks. Do not log student records or credentials.
- Replit documents 30-day deployment-log retention. Set an external retention and alerting policy if the institution needs longer audit history.

See [Monitoring your app](https://docs.replit.com/features/publishing/monitoring-a-deployment) for current tool behavior.

## Test coverage

Unit tests exercise successful enrollment, missing prerequisites, duplicate enrollment, full courses, closed registration, transaction rollback after a database error, and repeatable demo seeding. API integration tests exercise catalog eligibility, successful enrollment and schedule refresh, prerequisite rejection, and the health endpoint.

## Scope and limitations

- The demo uses one synthetic student and synthetic courses.
- Authentication, role permissions, withdrawals, timetable conflicts, payment checks, and registration-window administration are outside this Task 4 slice.
- SQLite supports local demonstration only. Production concurrency and persistence require PostgreSQL.
- The seat decrement is an atomic conditional database update and the enrollment record is protected by a unique constraint. Run production concurrency testing against the selected PostgreSQL service before real use.
