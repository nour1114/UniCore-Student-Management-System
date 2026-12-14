from io import StringIO

from django.core.management import call_command
from django.test import TestCase

from enrollment.models import Course, Enrollment, Student
from enrollment.services import enroll_student


class DemoSeedCommandTests(TestCase):
    def test_rerunning_seed_keeps_enrollment_and_updated_seat_count(self):
        call_command("seed_demo", stdout=StringIO())
        student = Student.objects.get(student_number="DEMO-1001")
        course = Course.objects.get(code="CS201")

        enroll_student(student.pk, course.pk)
        call_command("seed_demo", stdout=StringIO())

        course.refresh_from_db()
        self.assertEqual(course.seats_remaining, 2)
        self.assertEqual(Enrollment.objects.filter(student=student, course=course).count(), 1)
        self.assertIsNotNone(student.user)
        self.assertEqual(student.user.username, "alex")
