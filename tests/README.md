# Automated tests

The Django test suite covers UC-07 enrollment business rules, API behavior,
role-protected portal endpoints, demo-data seeding and the end-to-end HTTP
enrollment journey.

## Run locally

From the repository root:

```bash
pip install -r requirements.txt
python backend/manage.py test enrollment
```

To measure coverage:

```bash
pip install coverage
cd backend
coverage run --source=enrollment manage.py test enrollment
coverage report -m
```

## Test organization

| Test module | Test level | Coverage |
|---|---|---|
| `test_services.py` | Unit + database concurrency | Enrollment rules, transaction rollback, final-seat race and duplicate concurrent requests (PostgreSQL only) |
| `test_api.py` | API integration | Catalog eligibility, authenticated enrollment, schedule updates, authorization and health endpoint |
| `test_enrollment_flow_integration.py` | API integration | Browse → enroll → schedule, duplicate/full/closed/prerequisite rejection, invalid payloads, unknown course and sign-out |
| `test_portal_api.py` | API integration | Student, instructor and administrator portal endpoints and role permissions |
| `test_seed_demo.py` | Unit/integration | Repeatable synthetic demo-data seeding |

GitHub Actions runs the suite on SQLite and PostgreSQL. Concurrency tests are
skipped on SQLite because it does not implement PostgreSQL row-level locking;
the PostgreSQL job runs them against PostgreSQL 16.

The workflow is a test/CI workflow, not a production deployment workflow.
