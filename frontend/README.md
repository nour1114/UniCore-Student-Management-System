# Frontend

The responsive course-registration interface is in `index.html` and `static/`. Django serves the page and its same-origin API calls, so no separate frontend server is required.

The page loads the seeded demo student, searches the catalog, submits eligible enrollments, and refreshes the student's schedule and seat counts from the API. It uses synthetic data only.
