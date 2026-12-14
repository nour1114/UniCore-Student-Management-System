from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from unittest.mock import patch

from django.conf import settings
from django.db import DatabaseError
from django.db import close_old_connections, connections
from django.test import TestCase, TransactionTestCase
from django.test.utils import skipUnless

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


@skipUnless(
    "postgresql" in settings.DATABASES["default"]["ENGINE"],
    "Concurrent enrollment integration tests require PostgreSQL.",
)
class EnrollmentPostgreSQLConcurrencyTests(TransactionTestCase):
    concurrency = 8

    def setUp(self):
        self.course = Course.objects.create(
            code="CS301",
            title="Concurrent Systems",
            department="Computer Science",
            instructor="Test Instructor",
            seat_capacity=self.concurrency,
            seats_remaining=1,
        )
        self.students = [
            Student.objects.create(
                student_number=f"RACE-{number:04}",
                display_name=f"Race Student {number}",
                completed_courses=[],
            )
            for number in range(self.concurrency)
        ]

    def enroll_simultaneously(self, student_ids):
        start_together = Barrier(len(student_ids))

        def attempt_enrollment(student_id):
            close_old_connections()
            try:
                start_together.wait(timeout=15)
                try:
                    enroll_student(student_id, self.course.pk)
                    return "enrolled"
                except (AlreadyEnrolled, CourseFull) as error:
                    return type(error).__name__
            finally:
                connections["default"].close()

        with ThreadPoolExecutor(max_workers=len(student_ids)) as executor:
            return list(executor.map(attempt_enrollment, student_ids))

    def test_only_one_simultaneous_student_gets_the_final_seat(self):
        results = self.enroll_simultaneously(
            [student.pk for student in self.students]
        )

        self.assertEqual(results.count("enrolled"), 1)
        self.assertEqual(results.count("CourseFull"), self.concurrency - 1)
        self.course.refresh_from_db()
        self.assertEqual(self.course.seats_remaining, 0)
        self.assertGreaterEqual(self.course.seats_remaining, 0)
        self.assertEqual(Enrollment.objects.filter(course=self.course).count(), 1)

    def test_simultaneous_duplicate_requests_consume_only_one_seat(self):
        self.course.seats_remaining = 2
        self.course.save(update_fields=["seats_remaining"])
        student_id = self.students[0].pk

        results = self.enroll_simultaneously([student_id] * self.concurrency)

        self.assertEqual(results.count("enrolled"), 1)
        self.assertEqual(
            results.count("AlreadyEnrolled"), self.concurrency - 1
        )
        self.course.refresh_from_db()
        self.assertEqual(self.course.seats_remaining, 1)
        self.assertGreaterEqual(self.course.seats_remaining, 0)
        self.assertEqual(Enrollment.objects.filter(course=self.course).count(), 1)
