# Database

The Task 4 demo defines `Student`, `Course`, and `Enrollment` tables in Django migrations. Enrollment has a unique student-course constraint, and seat counts update in the same database transaction as the enrollment record.

Local development uses SQLite. Publishing requires PostgreSQL configured with `DATABASE_URL`; do not use local SQLite for an Autoscale deployment. The demo seed command creates synthetic records only:

```sh
python backend/manage.py migrate
python backend/manage.py seed_demo
```

Real student records, payment data, and credentials must not be added to the demo database.
