# Task 4 — UC-07 Course Enrollment

## 1. Selected business flow

Task 3 selected **UC-07: Enroll in Course**. This flow is implemented as a
working vertical slice across the browser frontend, Django REST API and
database.

### User journey

1. A student signs in using a school-provisioned account.
2. The frontend requests the course catalog for the authenticated student.
3. The backend checks registration status, prerequisites, duplicate enrollment
   and available seats.
4. A valid request creates an enrollment record and decrements one seat inside
   a database transaction.
5. The frontend refreshes the catalog and the student's schedule.
6. Invalid requests return a meaningful HTTP error and do not reserve a seat.

### Implementation

- **Frontend:** responsive HTML, CSS and vanilla JavaScript in `frontend/`,
  served by Django from the same origin.
- **Backend:** Python 3.12+, Django and Django REST Framework in `backend/`.
- **Authentication:** Django session authentication with CSRF protection.
  The signed-in account determines the student profile; the browser does not
  submit a trusted student ID.
- **Database:** SQLite for local development; PostgreSQL for hosted use.
- **Business rules:** `backend/enrollment/services.py`.
- **Data integrity:** a database uniqueness constraint prevents duplicate
  student/course records. Enrollment is transactional and uses a conditional
  seat update; PostgreSQL tests exercise concurrent requests.
- **Demo data:** fictional records created by `seed_demo`.

The wider student, instructor and administrator portal screens are supporting
prototype functionality. Tuition payments are simulated records only; no
real card is charged.

## 2. Run the application

From the repository root:

```bash
pip install -r requirements.txt
python backend/manage.py migrate
python backend/manage.py seed_demo
python backend/manage.py runserver 0.0.0.0:5000
```

Open http://localhost:5000.

The synthetic student account is `alex` / `demo1234`. Demo sign-in is
available only when `DEBUG=true`. Do not enable demo accounts in a real
deployment.

## 3. API reference

All student and staff portal endpoints require an authenticated session.
The health endpoint and authentication bootstrap routes are public.

| Method | Route | Purpose |
|---|---|---|
| GET | `/api/auth/csrf/` | Set/read CSRF token |
| GET | `/api/auth/session/` | Return the current session identity |
| POST | `/api/auth/login/` | Sign in |
| POST | `/api/auth/demo-login/` | Local demo sign-in (DEBUG only) |
| POST | `/api/auth/logout/` | Sign out |
| GET | `/api/courses/` | List courses and eligibility for the signed-in student |
| GET | `/api/schedule/` | Read the signed-in student's schedule |
| POST | `/api/enrollments/` | Enroll using JSON body `{"course_id": 1}` |
| GET | `/api/health/` | Check application and database availability |

Other student, instructor and administrator portal routes are listed in
`backend/enrollment/urls.py`.

Typical enrollment responses:

- `201 Created`: enrollment succeeded.
- `400 Bad Request`: invalid request payload.
- `403 Forbidden`: no valid signed-in student account.
- `404 Not Found`: course does not exist.
- `409 Conflict`: prerequisite missing, course full, registration closed or
  the student is already enrolled.
- `500 Internal Server Error`: unexpected database failure; the transaction
  is rolled back.

## 4. Unit and integration testing

Run all enrollment app tests:

```bash
python backend/manage.py test enrollment
```

The suite includes unit tests for business rules and transaction rollback,
API integration tests for authentication and endpoint behavior, portal API
tests, repeatable seed-data tests and a full browse/enroll/schedule journey.

GitHub Actions runs the suite in two environments:

- **SQLite:** unit and API integration feedback on pushes and pull requests.
- **PostgreSQL 16:** database integration and concurrency tests. PostgreSQL is
  required for the row-level locking behavior tested by concurrent enrollment.

See [tests/README.md](../tests/README.md) for the test map and coverage command.

## 5. What is needed to publish it to the world?

A small hosted deployment needs:

1. **Application hosting** that supports Python/Django and a WSGI process
   (for example Render or Railway).
2. **Managed PostgreSQL** so data persists across application restarts and
   multiple instances share the same database.
3. **Environment variables/secrets:**
   - `DEBUG=false`
   - `SESSION_SECRET`: long, randomly generated secret
   - `DATABASE_URL`: provider's PostgreSQL connection URL
   - `ALLOWED_HOSTS`: deployed hostname
   - `CSRF_TRUSTED_ORIGINS`: HTTPS origin, including scheme
   - `LOG_LEVEL=INFO`
4. **HTTPS and a domain.** The hosting provider can supply TLS and a default
   subdomain; a custom domain is optional.
5. **Build and start configuration:**

   Build:
   ```bash
   pip install -r requirements.txt
   ```

   Pre-deploy:
   ```bash
   python backend/manage.py migrate --noinput
   python backend/manage.py collectstatic --noinput
   ```

   Start:
   ```bash
   gunicorn --chdir backend --bind 0.0.0.0:$PORT unicore_backend.wsgi:application
   ```

6. **Operational safeguards before real users:** secure account provisioning,
   Django password validators, login rate limiting, database backups and
   restore tests, data-retention rules, access review and a privacy/security
   assessment.

This repository is a course prototype, not a production-ready student
information system. Do not deploy real student records or payment details.

## 6. Expected running costs

Prices below are provider-published starting prices checked on **15 December
2026**. Actual cost depends on region, usage, storage, backups, bandwidth,
taxes and plan changes. Free tiers may have sleep, resource or retention
limits.

| Hosting option | Planning estimate | Notes |
|---|---:|---|
| Render small paid web service + smallest paid PostgreSQL | About **US$13/month** before tax | Listed starting points are US$7/month for a small web service and US$6/month for PostgreSQL. This is a basic starting configuration, not a production sizing recommendation. |
| Railway Hobby | **US$5/month minimum**, then usage above included credit | The plan includes US$5 of monthly resource usage. CPU, memory, storage and network use determine whether the bill exceeds the minimum. App and database resources both count. |
| Custom domain | Optional; commonly billed annually | A provider subdomain can be used for a course demo. Domain prices depend on registrar and extension. |

For a low-traffic class demonstration, begin with the smallest suitable
configuration and set a billing alert or spending limit where supported.
Re-check provider pricing before purchasing:

- [Render pricing](https://render.com/pricing)
- [Railway pricing](https://docs.railway.com/pricing)
- [Railway usage and billing](https://docs.railway.com/pricing/understanding-your-bill)

## 7. How should it be monitored?

| Area | What to monitor | How |
|---|---|---|
| Availability | Application and database reachability | Poll `GET /api/health/` with an uptime monitor; alert after repeated failures. |
| Errors | HTTP 5xx responses and unhandled exceptions | Review host logs; optionally connect Sentry with sensitive-data scrubbing. |
| Performance | Response latency, CPU and memory | Use hosting metrics and alert on sustained resource pressure. |
| Database | Connections, storage and backup status | Use managed database metrics and regularly test a restore. |
| Enrollment behavior | Successful enrollments and rejection reason codes | Review application logs and rejection rates during registration periods. |
| Security | Repeated failed sign-ins and suspicious access | Review authentication warnings and add rate limiting before production. |

The application exposes `/api/health/`, which returns HTTP 200 when the app
can reach its database and HTTP 503 when the database check fails. Django logs
are written to standard output so the hosting platform can collect them.
`LOG_LEVEL` controls verbosity. Logs must not contain passwords, session
tokens or student personal data.

Recommended alerts: health check failure, sustained 5xx rate, database
unavailable, repeated enrollment transaction failures, and database storage
approaching its limit.

## 8. Scope and limitations

- The implemented graded business flow is UC-07 course enrollment.
- Synthetic demo records are used; no real student data is included in the
  demo flow.
- Tuition payments are simulated and do not process real cards or bank
  transactions.
- Withdrawals, timetable-conflict validation and integration with a real
  university SIS/payment gateway are outside this implementation.
- Production deployment, operational backups, external alert routing and
  formal security/privacy review must be completed before real-world use.
