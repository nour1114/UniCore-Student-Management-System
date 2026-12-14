# Tests

Run the UC-07 unit and API integration tests from the repository root:

```sh
python backend/manage.py test enrollment
```

Coverage includes success, prerequisites, duplicate enrollment, full courses, closed registration, transaction rollback, repeatable demo seeding, catalog eligibility, schedule updates, and the health endpoint.
