from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

from enrollment.models import (
    AcademicRecord,
    Announcement,
    Course,
    Enrollment,
    StaffProfile,
    Student,
    TuitionCharge,
    TuitionPayment,
)


DEMO_USERNAME = "alex"
DEMO_PASSWORD = "demo1234"
INSTRUCTOR_USERNAME = "sarah"
ADMIN_USERNAME = "admin"


def _ensure_user(User, username, first_name, last_name, is_staff=False):
    user, created = User.objects.get_or_create(
        username=username,
        defaults={
            "first_name": first_name,
            "last_name": last_name,
            "is_staff": is_staff,
        },
    )
    if created or not user.has_usable_password():
        user.set_password(DEMO_PASSWORD)
        user.save(update_fields=["password"])
    return user


class Command(BaseCommand):
    help = "Load synthetic student, instructor, admin, and course data for the UniCore prototype."

    def handle(self, *args, **options):
        User = get_user_model()
        demo_user = _ensure_user(User, DEMO_USERNAME, "Alex", "Morgan")
        sara_user = _ensure_user(User, "sara", "Sara", "Khaled")
        youssef_user = _ensure_user(User, "youssef", "Youssef", "Tarek")
        instructor_user = _ensure_user(User, INSTRUCTOR_USERNAME, "Sarah", "Jenkins")
        admin_user = _ensure_user(User, ADMIN_USERNAME, "Hany", "Mansour", is_staff=True)

        student, _ = Student.objects.update_or_create(
            student_number="DEMO-1001",
            defaults={
                "user": demo_user,
                "display_name": "Alex Morgan",
                "completed_courses": ["CS101"],
                "program": "B.S. Computer Science",
                "standing": "Junior",
                "gpa": Decimal("3.74"),
                "advisor_name": "Dr. Amanda Wright",
                "credits_completed": 84,
                "credits_required": 120,
                "academic_status": "Good Standing",
            },
        )
        sara, _ = Student.objects.update_or_create(
            student_number="DEMO-1002",
            defaults={
                "user": sara_user,
                "display_name": "Sara Khaled",
                "completed_courses": ["CS101", "CS201"],
                "program": "B.S. Computer Science",
                "standing": "Senior",
                "gpa": Decimal("3.88"),
                "advisor_name": "Dr. Amanda Wright",
                "credits_completed": 102,
                "credits_required": 120,
                "academic_status": "Dean's List",
            },
        )
        youssef, _ = Student.objects.update_or_create(
            student_number="DEMO-1003",
            defaults={
                "user": youssef_user,
                "display_name": "Youssef Tarek",
                "completed_courses": ["CS101"],
                "program": "B.S. Data Science",
                "standing": "Sophomore",
                "gpa": Decimal("2.45"),
                "advisor_name": "Dr. Omar Nabil",
                "credits_completed": 48,
                "credits_required": 120,
                "academic_status": "Academic Review",
            },
        )

        StaffProfile.objects.update_or_create(
            staff_number="FAC-201",
            defaults={
                "user": instructor_user,
                "role": StaffProfile.ROLE_INSTRUCTOR,
                "display_name": "Dr. Sarah Jenkins",
                "department": "Computer Science",
            },
        )
        StaffProfile.objects.update_or_create(
            staff_number="ADM-001",
            defaults={
                "user": admin_user,
                "role": StaffProfile.ROLE_ADMIN,
                "display_name": "Dr. Hany Mansour",
                "department": "Academic Affairs",
            },
        )

        course_specs = [
            {
                "code": "CS150",
                "title": "Fundamentals of Computing",
                "department": "Computer Science",
                "section": "01",
                "instructor": "Dr. Sarah Jenkins",
                "credits": 3,
                "seat_capacity": 25,
                "seats_remaining": 24,
                "prerequisite_codes": [],
                "registration_open": True,
                "schedule_slot": "Mon / Wed 09:00 AM",
                "room": "Science Hall 204",
                "category": "Major Core",
            },
            {
                "code": "CS201",
                "title": "Data Structures and Algorithms",
                "department": "Computer Science",
                "section": "02",
                "instructor": "Dr. Sarah Jenkins",
                "credits": 3,
                "seat_capacity": 30,
                "seats_remaining": 3,
                "prerequisite_codes": ["CS101"],
                "registration_open": True,
                "schedule_slot": "Tue / Thu 11:00 AM",
                "room": "Tech Center 112",
                "category": "Major Core",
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
                "schedule_slot": "Mon / Wed 01:00 PM",
                "room": "Math Building 305",
                "category": "Major Core",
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
                "schedule_slot": "Tue / Thu 02:30 PM",
                "room": "AI Lab 401",
                "category": "Electives",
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
                "schedule_slot": "Wed 03:30 PM",
                "room": "Arts Wing 108",
                "category": "Gen Ed",
            },
        ]
        for spec in course_specs:
            Course.objects.get_or_create(code=spec["code"], defaults=spec)

        cs150 = Course.objects.get(code="CS150")
        cs201 = Course.objects.get(code="CS201")
        Enrollment.objects.get_or_create(
            student=student,
            course=cs150,
            defaults={"attendance_rate": 96, "grade_score": Decimal("91.50"), "letter_grade": "A-"},
        )
        Enrollment.objects.get_or_create(
            student=sara,
            course=cs150,
            defaults={"attendance_rate": 98, "grade_score": Decimal("95.00"), "letter_grade": "A"},
        )
        Enrollment.objects.get_or_create(
            student=youssef,
            course=cs201,
            defaults={"attendance_rate": 78, "grade_score": Decimal("74.00"), "letter_grade": "C"},
        )

        if not TuitionCharge.objects.filter(student=student).exists():
            TuitionCharge.objects.bulk_create(
                [
                    TuitionCharge(
                        student=student,
                        term="Spring 2027",
                        description="Undergraduate Tuition (Full-Time)",
                        amount=Decimal("4200.00"),
                    ),
                    TuitionCharge(
                        student=student,
                        term="Spring 2027",
                        description="Computer Lab & Technology Fee",
                        amount=Decimal("320.00"),
                    ),
                    TuitionCharge(
                        student=student,
                        term="Spring 2027",
                        description="Student Services & Library Fee",
                        amount=Decimal("180.00"),
                    ),
                    TuitionCharge(
                        student=student,
                        term="Fall 2026",
                        description="Undergraduate Tuition (Full-Time)",
                        amount=Decimal("4200.00"),
                    ),
                ]
            )

        if not TuitionPayment.objects.filter(student=student).exists():
            TuitionPayment.objects.bulk_create(
                [
                    TuitionPayment(
                        student=student,
                        term="Fall 2026",
                        amount=Decimal("4200.00"),
                        method="eCheck / ACH (Demo)",
                        reference="UC-PAY-88210",
                        status="Recorded (Demo)",
                    ),
                    TuitionPayment(
                        student=student,
                        term="Spring 2027",
                        amount=Decimal("3450.00"),
                        method="Card (Demo)",
                        reference="UC-PAY-91042",
                        status="Recorded (Demo)",
                    ),
                ]
            )

        if not AcademicRecord.objects.filter(student=student).exists():
            AcademicRecord.objects.bulk_create(
                [
                    AcademicRecord(
                        student=student,
                        term="Fall 2026",
                        course_code="CS101",
                        course_title="Introduction to Programming",
                        category="Major Core",
                        credits=3,
                        letter_grade="A",
                        grade_points=Decimal("4.00"),
                    ),
                    AcademicRecord(
                        student=student,
                        term="Fall 2026",
                        course_code="CS215",
                        course_title="Computer Organization",
                        category="Major Core",
                        credits=3,
                        letter_grade="A-",
                        grade_points=Decimal("3.70"),
                    ),
                    AcademicRecord(
                        student=student,
                        term="Spring 2026",
                        course_code="CS240",
                        course_title="Database Systems",
                        category="Major Core",
                        credits=3,
                        letter_grade="B+",
                        grade_points=Decimal("3.30"),
                    ),
                    AcademicRecord(
                        student=student,
                        term="Spring 2026",
                        course_code="STAT210",
                        course_title="Probability & Statistics",
                        category="Tech Electives",
                        credits=3,
                        letter_grade="A",
                        grade_points=Decimal("4.00"),
                    ),
                    AcademicRecord(
                        student=student,
                        term="Fall 2025",
                        course_code="ENG102",
                        course_title="Academic Composition",
                        category="General Education",
                        credits=3,
                        letter_grade="A-",
                        grade_points=Decimal("3.70"),
                    ),
                    AcademicRecord(
                        student=student,
                        term="Fall 2025",
                        course_code="HIST120",
                        course_title="Modern World History",
                        category="General Education",
                        credits=3,
                        letter_grade="B+",
                        grade_points=Decimal("3.30"),
                    ),
                ]
            )

        if not Announcement.objects.exists():
            Announcement.objects.bulk_create(
                [
                    Announcement(
                        course=cs150,
                        author_name="Dr. Sarah Jenkins",
                        title="CS150 Lab 3 Starter Files Posted",
                        body="Review the lab rubric before Wednesday's session in Science Hall 204.",
                    ),
                    Announcement(
                        course=None,
                        author_name="Registrar's Office",
                        title="Spring 2027 Add/Drop Window Open",
                        body="Course enrollment remains open through Friday at 5:00 PM.",
                    ),
                    Announcement(
                        course=None,
                        author_name="Student Accounts",
                        title="Installment #2 Due Soon",
                        body="Review your itemized balance on the Tuition & Fees screen.",
                    ),
                ]
            )

        self.stdout.write(
            self.style.SUCCESS(
                f"Loaded {len(course_specs)} synthetic courses and demo accounts for UniCore."
            )
        )
