"""HTTP-level integration tests for the UC-07 course-enrollment journey."""

from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient

from enrollment.models import Course, Enrollment, Student

User = get_user_model()


class EnrollmentFlowIntegrationTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username="flow-student",
            password="test-password-123",
        )
        self.student = Student.objects.create(
            user=self.user,
            student_number="FLOW-1001",
            display_name="Flow Student",
            completed_courses=["CS101"],
        )
        self.course = Course.objects.create(
            code="CS201",
            title="Data Structures",
            department="Computer Science",
            instructor="Test Instructor",
            seat_capacity=1,
            seats_remaining=1,
            prerequisite_codes=["CS101"],
        )
        self.client.force_login(self.user)

    def enroll(self, course_id):
        return self.client.post(
            "/api/enrollments/",
            {"course_id": course_id},
            format="json",
        )

    def test_browse_enroll_and_verify_updated_schedule(self):
        catalog = self.client.get("/api/courses/")
        self.assertEqual(catalog.status_code, 200)
        self.assertTrue(catalog.data["courses"][0]["can_enroll"])

        response = self.enroll(self.course.pk)

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["seats_remaining"], 0)
        self.assertEqual(Enrollment.objects.filter(student=self.student).count(), 1)

        schedule = self.client.get("/api/schedule/")
        self.assertEqual(schedule.status_code, 200)
        self.assertEqual([item["code"] for item in schedule.data["courses"]], ["CS201"])

        updated_catalog = self.client.get("/api/courses/")
        self.assertFalse(updated_catalog.data["courses"][0]["can_enroll"])

    def test_duplicate_enrollment_is_rejected_without_consuming_another_seat(self):
        self.course.seat_capacity = 5
        self.course.seats_remaining = 5
        self.course.save(update_fields=["seat_capacity", "seats_remaining"])
        self.assertEqual(self.enroll(self.course.pk).status_code, 201)

        duplicate = self.enroll(self.course.pk)

        self.assertEqual(duplicate.status_code, 409)
        self.assertEqual(duplicate.data["code"], "already_enrolled")
        self.assertEqual(Enrollment.objects.filter(student=self.student).count(), 1)
        self.course.refresh_from_db()
        self.assertEqual(self.course.seats_remaining, 4)

    def test_full_course_is_rejected(self):
        self.course.seats_remaining = 0
        self.course.save(update_fields=["seats_remaining"])

        response = self.enroll(self.course.pk)

        self.assertEqual(response.status_code, 409)
        self.assertEqual(response.data["code"], "course_full")
        self.assertFalse(Enrollment.objects.filter(student=self.student).exists())

    def test_closed_registration_is_rejected_without_changing_seats(self):
        self.course.registration_open = False
        self.course.save(update_fields=["registration_open"])

        response = self.enroll(self.course.pk)

        self.assertEqual(response.status_code, 409)
        self.assertEqual(response.data["code"], "registration_closed")
        self.course.refresh_from_db()
        self.assertEqual(self.course.seats_remaining, 1)

    def test_missing_prerequisite_is_rejected(self):
        self.student.completed_courses = []
        self.student.save(update_fields=["completed_courses"])

        response = self.enroll(self.course.pk)

        self.assertEqual(response.status_code, 409)
        self.assertEqual(response.data["code"], "prerequisites_not_met")
        self.assertEqual(response.data["missing_prerequisites"], ["CS101"])
        self.assertFalse(Enrollment.objects.filter(student=self.student).exists())

    def test_unknown_course_returns_not_found(self):
        response = self.enroll(999999)
        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.data["code"], "not_found")

    def test_invalid_payload_returns_bad_request(self):
        for payload in ({}, {"course_id": "not-an-id"}, {"course_id": None}):
            response = self.client.post("/api/enrollments/", payload, format="json")
            self.assertEqual(response.status_code, 400, payload)

    def test_signed_out_user_cannot_enroll(self):
        anonymous_client = APIClient()

        response = anonymous_client.post(
            "/api/enrollments/",
            {"course_id": self.course.pk},
            format="json",
        )

        self.assertIn(response.status_code, (401, 403))
        self.assertFalse(Enrollment.objects.exists())

    def test_sign_out_ends_the_authenticated_session(self):
        response = self.client.post("/api/auth/logout/", {}, format="json")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.client.get("/api/courses/").status_code, 403)
