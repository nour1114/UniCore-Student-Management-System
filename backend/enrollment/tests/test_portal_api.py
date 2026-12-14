from decimal import Decimal
from io import StringIO

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase
from rest_framework.test import APIClient

from enrollment.models import Course, Enrollment, Student

User = get_user_model()


class UniCorePortalApiTests(TestCase):
    def setUp(self):
        call_command("seed_demo", stdout=StringIO())
        self.client = APIClient()
        self.student_user = User.objects.get(username="alex")
        self.instructor_user = User.objects.get(username="sarah")
        self.admin_user = User.objects.get(username="admin")

    def test_student_dashboard_tuition_and_progress_endpoints(self):
        self.client.force_login(self.student_user)

        dashboard = self.client.get("/api/student/dashboard/")
        self.assertEqual(dashboard.status_code, 200)
        self.assertEqual(dashboard.data["student"]["student_number"], "DEMO-1001")
        self.assertGreaterEqual(dashboard.data["summary"]["enrolled_courses"], 1)

        tuition = self.client.get("/api/student/tuition/")
        self.assertEqual(tuition.status_code, 200)
        initial_balance = Decimal(str(tuition.data["summary"]["balance_due"]))
        self.assertGreater(initial_balance, 0)

        payment = self.client.post(
            "/api/student/tuition/pay/",
            {"amount": "250.00", "method": "Card"},
            format="json",
        )
        self.assertEqual(payment.status_code, 201)
        self.assertEqual(
            Decimal(str(payment.data["summary"]["balance_due"])),
            initial_balance - Decimal("250.00"),
        )

        progress = self.client.get("/api/student/progress/")
        self.assertEqual(progress.status_code, 200)
        self.assertEqual(len(progress.data["categories"]), 3)
        self.assertGreaterEqual(len(progress.data["records"]), 1)

    def test_instructor_workflow_and_role_protection(self):
        self.client.force_login(self.student_user)
        self.assertEqual(self.client.get("/api/instructor/dashboard/").status_code, 403)

        self.client.force_login(self.instructor_user)
        dashboard = self.client.get("/api/instructor/dashboard/")
        self.assertEqual(dashboard.status_code, 200)
        enrollment_id = dashboard.data["roster"][0]["enrollment_id"]

        att = self.client.post(
            "/api/instructor/attendance/",
            {"enrollment_id": enrollment_id, "attendance_rate": 89},
            format="json",
        )
        self.assertEqual(att.status_code, 200)
        self.assertEqual(att.data["attendance_rate"], 89)

        grade = self.client.post(
            "/api/instructor/grades/",
            {"enrollment_id": enrollment_id, "grade_score": 94.5},
            format="json",
        )
        self.assertEqual(grade.status_code, 200)
        self.assertEqual(grade.data["letter_grade"], "A")

        announcement = self.client.post(
            "/api/instructor/announcements/",
            {"title": "Office Hours", "body": "Thursday at 2 PM."},
            format="json",
        )
        self.assertEqual(announcement.status_code, 201)

    def test_admin_portal_workflow_and_role_protection(self):
        self.client.force_login(self.instructor_user)
        self.assertEqual(self.client.get("/api/admin-portal/overview/").status_code, 403)

        self.client.force_login(self.admin_user)
        overview = self.client.get("/api/admin-portal/overview/")
        self.assertEqual(overview.status_code, 200)
        self.assertGreaterEqual(overview.data["summary"]["total_students"], 3)

        course = Course.objects.get(code="ENG210")
        toggle = self.client.post(
            f"/api/admin-portal/courses/{course.pk}/",
            {"registration_open": True},
            format="json",
        )
        self.assertEqual(toggle.status_code, 200)
        course.refresh_from_db()
        self.assertTrue(course.registration_open)

        enrollment = Enrollment.objects.first()
        publish = self.client.post(
            f"/api/admin-portal/grades/{enrollment.pk}/publish/",
            {},
            format="json",
        )
        self.assertEqual(publish.status_code, 200)
        enrollment.refresh_from_db()
        self.assertTrue(enrollment.grade_published)
