# Frontend

The responsive course-registration interface is in `index.html` and `static/`. Django serves the page and its same-origin API calls, so no separate frontend server is required.

Students sign in with a school-provisioned account linked to a student record.
After sign-in, the page searches the course catalog, submits eligible enrollments,
and refreshes the signed-in student's schedule and seat counts. It uses synthetic
course data only.
