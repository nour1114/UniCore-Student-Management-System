from django.test import TestCase
from rest_framework.test import APIClient

from enrollment.models import Course, Student


class EnrollmentApiTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.student = Student.objects.create(
            student_number="TEST-2001",
            display_name="Integration Student",
            completed_courses=["CS101"],
        )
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
        response = self.client.get(
            "/api/courses/", {"student_id": self.student.pk}
        )

        self.assertEqual(response.status_code, 200)
        course = response.data["courses"][0]
        self.assertTrue(course["can_enroll"])
        self.assertEqual(course["missing_prerequisites"], [])

    def test_enrollment_endpoint_updates_schedule_and_seat_count(self):
        response = self.client.post(
            "/api/enrollments/",
            {"student_id": self.student.pk, "course_id": self.course.pk},
            format="json",
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["seats_remaining"], 1)
        schedule = self.client.get(
            "/api/schedule/", {"student_id": self.student.pk}
        )
        self.assertEqual(schedule.status_code, 200)
        self.assertEqual(schedule.data["courses"][0]["code"], "CS201")

    def test_enrollment_endpoint_returns_conflict_for_prerequisite_failure(self):
        self.student.completed_courses = []
        self.student.save(update_fields=["completed_courses"])

        response = self.client.post(
            "/api/enrollments/",
            {"student_id": self.student.pk, "course_id": self.course.pk},
            format="json",
        )

        self.assertEqual(response.status_code, 409)
        self.assertEqual(response.data["code"], "prerequisites_not_met")
        self.assertEqual(response.data["missing_prerequisites"], ["CS101"])

    def test_health_endpoint_checks_database(self):
        response = self.client.get("/api/health/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data, {"status": "ok", "database": "ok"})
