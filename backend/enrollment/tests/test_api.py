from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from rest_framework.test import APIClient

from enrollment.models import Course, Enrollment, Student

User = get_user_model()


class EnrollmentApiTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.student = Student.objects.create(
            student_number="TEST-2001",
            display_name="Integration Student",
            completed_courses=["CS101"],
        )
        self.user = User.objects.create_user(
            username="student-2001", password="test-password"
        )
        self.student.user = self.user
        self.student.save(update_fields=["user"])
        self.course = Course.objects.create(
            code="CS201",
            title="Data Structures",
            department="Computer Science",
            instructor="Test Instructor",
            seat_capacity=20,
            seats_remaining=2,
            prerequisite_codes=["CS101"],
        )

    def test_courses_endpoint_reports_eligibility_and_prerequisites(self):
        self.client.force_login(self.user)
        response = self.client.get("/api/courses/")

        self.assertEqual(response.status_code, 200)
        course = response.data["courses"][0]
        self.assertTrue(course["can_enroll"])
        self.assertEqual(course["missing_prerequisites"], [])

    def test_enrollment_endpoint_updates_schedule_and_seat_count(self):
        self.client.force_login(self.user)
        response = self.client.post(
            "/api/enrollments/",
            {"course_id": self.course.pk},
            format="json",
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["seats_remaining"], 1)
        schedule = self.client.get("/api/schedule/")
        self.assertEqual(schedule.status_code, 200)
        self.assertEqual(schedule.data["courses"][0]["code"], "CS201")

    def test_enrollment_endpoint_returns_conflict_for_prerequisite_failure(self):
        self.client.force_login(self.user)
        self.student.completed_courses = []
        self.student.save(update_fields=["completed_courses"])

        response = self.client.post(
            "/api/enrollments/",
            {"course_id": self.course.pk},
            format="json",
        )

        self.assertEqual(response.status_code, 409)
        self.assertEqual(response.data["code"], "prerequisites_not_met")
        self.assertEqual(response.data["missing_prerequisites"], ["CS101"])

    def test_student_apis_require_sign_in(self):
        self.assertEqual(self.client.get("/api/courses/").status_code, 403)
        self.assertEqual(self.client.get("/api/schedule/").status_code, 403)
        self.assertEqual(
            self.client.post(
                "/api/enrollments/", {"course_id": self.course.pk}, format="json"
            ).status_code,
            403,
        )

    def test_forged_student_ids_cannot_read_another_students_schedule(self):
        other_user = User.objects.create_user(
            username="student-2002", password="other-password"
        )
        other_student = Student.objects.create(
            user=other_user,
            student_number="TEST-2002",
            display_name="Other Student",
            completed_courses=[],
        )
        other_course = Course.objects.create(
            code="HIST110",
            title="World History",
            department="History",
            instructor="Test Instructor",
            seat_capacity=10,
            seats_remaining=10,
        )
        Enrollment.objects.create(student=other_student, course=other_course)

        self.client.force_login(self.user)
        schedule = self.client.get(
            "/api/schedule/", {"student_id": other_student.pk}
        )
        catalog = self.client.get(
            "/api/courses/", {"student_id": other_student.pk}
        )

        self.assertEqual(schedule.status_code, 200)
        self.assertEqual(schedule.data["courses"], [])
        self.assertFalse(
            next(course for course in catalog.data["courses"] if course["id"] == other_course.pk)[
                "is_enrolled"
            ]
        )

    def test_forged_student_id_cannot_enroll_for_another_student(self):
        other_user = User.objects.create_user(
            username="student-2002", password="other-password"
        )
        other_student = Student.objects.create(
            user=other_user,
            student_number="TEST-2002",
            display_name="Other Student",
            completed_courses=["CS101"],
        )

        self.client.force_login(self.user)
        response = self.client.post(
            "/api/enrollments/",
            {"student_id": other_student.pk, "course_id": self.course.pk},
            format="json",
        )

        self.assertEqual(response.status_code, 201)
        self.assertTrue(
            Enrollment.objects.filter(
                student=self.student, course=self.course
            ).exists()
        )
        self.assertFalse(
            Enrollment.objects.filter(
                student=other_student, course=self.course
            ).exists()
        )

    def test_authenticated_user_without_student_profile_is_denied(self):
        unlinked_user = User.objects.create_user(
            username="staff-user", password="staff-password"
        )
        self.client.force_login(unlinked_user)

        self.assertEqual(self.client.get("/api/courses/").status_code, 403)
        self.assertEqual(self.client.get("/api/schedule/").status_code, 403)

    def test_sign_in_requires_csrf_and_valid_student_credentials(self):
        client = APIClient(enforce_csrf_checks=True)
        csrf_response = client.get("/api/auth/csrf/")
        token = csrf_response.json()["csrfToken"]
        credentials = {"username": self.user.username, "password": "test-password"}

        rejected = client.post("/api/auth/login/", credentials, format="json")
        self.assertEqual(rejected.status_code, 403)

        signed_in = client.post(
            "/api/auth/login/",
            credentials,
            format="json",
            HTTP_X_CSRFTOKEN=token,
            HTTP_ORIGIN="https://preview.kirk.replit.dev",
        )
        self.assertEqual(signed_in.status_code, 200)
        self.assertTrue(signed_in.json()["authenticated"])
        session = client.get("/api/auth/session/")
        self.assertEqual(session.json()["student"]["student_number"], "TEST-2001")
        csrf_token = client.get("/api/auth/csrf/").json()["csrfToken"]
        signed_out = client.post(
            "/api/auth/logout/",
            {},
            format="json",
            HTTP_X_CSRFTOKEN=csrf_token,
        )
        self.assertEqual(signed_out.status_code, 200)
        self.assertFalse(client.get("/api/auth/session/").json()["authenticated"])

    def test_session_enrollment_requires_csrf_token(self):
        client = APIClient(enforce_csrf_checks=True)
        client.force_login(self.user)
        csrf_response = client.get("/api/auth/csrf/")
        token = csrf_response.json()["csrfToken"]

        rejected = client.post(
            "/api/enrollments/",
            {"course_id": self.course.pk},
            format="json",
        )
        self.assertEqual(rejected.status_code, 403)

        accepted = client.post(
            "/api/enrollments/",
            {"course_id": self.course.pk},
            format="json",
            HTTP_X_CSRFTOKEN=token,
        )
        self.assertEqual(accepted.status_code, 201)

    def test_demo_sign_in_works_only_in_debug_mode(self):
        demo_user = User.objects.create_user(username="alex", password="demo-password")
        Student.objects.create(
            user=demo_user,
            student_number="DEMO-1001",
            display_name="Alex Morgan",
            completed_courses=["CS101"],
        )
        client = APIClient(enforce_csrf_checks=True)
        token = client.get("/api/auth/csrf/").json()["csrfToken"]

        with override_settings(DEBUG=True):
            allowed = client.post(
                "/api/auth/demo-login/", {}, format="json", HTTP_X_CSRFTOKEN=token
            )
            self.assertEqual(allowed.status_code, 200)
            self.assertEqual(allowed.json()["student"]["student_number"], "DEMO-1001")

        with override_settings(DEBUG=False):
            token = client.get("/api/auth/csrf/").json()["csrfToken"]
            disabled = client.post(
                "/api/auth/demo-login/", {}, format="json", HTTP_X_CSRFTOKEN=token
            )
            self.assertEqual(disabled.status_code, 404)

    def test_health_endpoint_checks_database(self):
        response = self.client.get("/api/health/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data, {"status": "ok", "database": "ok"})
