from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

from enrollment.models import Course, Enrollment, Student


DEMO_USERNAME = "alex"
DEMO_PASSWORD = "demo1234"


class Command(BaseCommand):
    help = "Load synthetic student and course data for the UC-07 demo."

    def handle(self, *args, **options):
        User = get_user_model()
        demo_user, created = User.objects.get_or_create(
            username=DEMO_USERNAME,
            defaults={"first_name": "Alex", "last_name": "Morgan"},
        )
        if created or not demo_user.has_usable_password():
            demo_user.set_password(DEMO_PASSWORD)
            demo_user.save(update_fields=["password"])

        student, _ = Student.objects.update_or_create(
            student_number="DEMO-1001",
            defaults={
                "user": demo_user,
                "display_name": "Alex Morgan",
                "completed_courses": ["CS101"],
            },
        )
        course_specs = [
            {
                "code": "CS150",
                "title": "Fundamentals of Computing",
                "department": "Computer Science",
                "section": "01",
                "instructor": "Dr. Maya Hassan",
                "credits": 3,
                "seat_capacity": 25,
                "seats_remaining": 24,
                "prerequisite_codes": [],
                "registration_open": True,
            },
            {
                "code": "CS201",
                "title": "Data Structures and Algorithms",
                "department": "Computer Science",
                "section": "02",
                "instructor": "Dr. Omar Nabil",
                "credits": 3,
                "seat_capacity": 30,
                "seats_remaining": 3,
                "prerequisite_codes": ["CS101"],
                "registration_open": True,
            },
            {
                "code": "MATH230",
                "title": "Discrete Mathematics",
                "department": "Mathematics",
                "section": "01",
                "instructor": "Dr. Salma Youssef",
                "credits": 3,
                "seat_capacity": 30,
                "seats_remaining": 0,
                "prerequisite_codes": [],
                "registration_open": True,
            },
            {
                "code": "CS320",
                "title": "Introduction to Machine Learning",
                "department": "Computer Science",
                "section": "01",
                "instructor": "Dr. Karim Samir",
                "credits": 3,
                "seat_capacity": 28,
                "seats_remaining": 8,
                "prerequisite_codes": ["CS201"],
                "registration_open": True,
            },
            {
                "code": "ENG210",
                "title": "Technical Writing",
                "department": "Humanities",
                "section": "03",
                "instructor": "Dr. Lina Fawzy",
                "credits": 2,
                "seat_capacity": 24,
                "seats_remaining": 10,
                "prerequisite_codes": [],
                "registration_open": False,
            },
        ]
        for spec in course_specs:
            Course.objects.get_or_create(code=spec["code"], defaults=spec)

        existing_course = Course.objects.get(code="CS150")
        Enrollment.objects.get_or_create(student=student, course=existing_course)
        self.stdout.write(
            self.style.SUCCESS(
                f"Loaded {len(course_specs)} synthetic courses for {student.student_number}."
            )
        )
