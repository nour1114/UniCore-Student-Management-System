from unittest.mock import patch

from django.db import DatabaseError
from django.test import TestCase

from enrollment.models import Course, Enrollment, Student
from enrollment.services import (
    AlreadyEnrolled,
    CourseFull,
    PrerequisitesNotMet,
    RegistrationClosed,
    enroll_student,
)


class EnrollmentServiceTests(TestCase):
    def setUp(self):
        self.student = Student.objects.create(
            student_number="TEST-1001",
            display_name="Test Student",
            completed_courses=["CS101"],
        )
        self.course = Course.objects.create(
            code="CS201",
            title="Data Structures",
            department="Computer Science",
            instructor="Test Instructor",
            seat_capacity=2,
            seats_remaining=2,
            prerequisite_codes=["CS101"],
        )

    def test_enrollment_creates_record_and_decrements_one_seat(self):
        enrollment, course = enroll_student(self.student.pk, self.course.pk)

        self.assertEqual(enrollment.student_id, self.student.pk)
        self.assertEqual(enrollment.course_id, self.course.pk)
        self.assertEqual(course.seats_remaining, 1)
        self.assertEqual(Enrollment.objects.count(), 1)

    def test_missing_prerequisite_does_not_consume_a_seat(self):
        self.student.completed_courses = []
        self.student.save(update_fields=["completed_courses"])

        with self.assertRaises(PrerequisitesNotMet) as error:
            enroll_student(self.student.pk, self.course.pk)

        self.assertEqual(error.exception.extra["missing_prerequisites"], ["CS101"])
        self.course.refresh_from_db()
        self.assertEqual(self.course.seats_remaining, 2)
        self.assertEqual(Enrollment.objects.count(), 0)

    def test_duplicate_registration_is_rejected_without_consuming_a_seat(self):
        Enrollment.objects.create(student=self.student, course=self.course)

        with self.assertRaises(AlreadyEnrolled):
            enroll_student(self.student.pk, self.course.pk)

        self.course.refresh_from_db()
        self.assertEqual(self.course.seats_remaining, 2)
        self.assertEqual(Enrollment.objects.count(), 1)

    def test_full_course_is_rejected(self):
        self.course.seats_remaining = 0
        self.course.save(update_fields=["seats_remaining"])

        with self.assertRaises(CourseFull):
            enroll_student(self.student.pk, self.course.pk)

        self.assertEqual(Enrollment.objects.count(), 0)

    def test_closed_registration_is_rejected(self):
        self.course.registration_open = False
        self.course.save(update_fields=["registration_open"])

        with self.assertRaises(RegistrationClosed):
            enroll_student(self.student.pk, self.course.pk)

        self.course.refresh_from_db()
        self.assertEqual(self.course.seats_remaining, 2)
        self.assertEqual(Enrollment.objects.count(), 0)

    def test_database_error_rolls_back_the_seat_update(self):
        with patch(
            "enrollment.services.Enrollment.objects.create",
            side_effect=DatabaseError("simulated database failure"),
        ):
            with self.assertRaises(DatabaseError):
                enroll_student(self.student.pk, self.course.pk)

        self.course.refresh_from_db()
        self.assertEqual(self.course.seats_remaining, 2)
        self.assertEqual(Enrollment.objects.count(), 0)
