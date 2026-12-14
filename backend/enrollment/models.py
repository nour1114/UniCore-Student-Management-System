from decimal import Decimal

from django.conf import settings
from django.db import models
from django.db.models import Q


class Student(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="student_profile",
    )
    student_number = models.CharField(max_length=24, unique=True)
    display_name = models.CharField(max_length=100)
    completed_courses = models.JSONField(default=list)
    program = models.CharField(max_length=120, default="B.S. Computer Science")
    standing = models.CharField(max_length=40, default="Junior")
    gpa = models.DecimalField(max_digits=3, decimal_places=2, default=Decimal("3.72"))
    advisor_name = models.CharField(max_length=100, default="Dr. Amanda Wright")
    credits_completed = models.PositiveSmallIntegerField(default=84)
    credits_required = models.PositiveSmallIntegerField(default=120)
    academic_status = models.CharField(max_length=40, default="Good Standing")

    def __str__(self):
        return f"{self.student_number} — {self.display_name}"


class StaffProfile(models.Model):
    ROLE_INSTRUCTOR = "instructor"
    ROLE_ADMIN = "admin"
    ROLE_CHOICES = [
        (ROLE_INSTRUCTOR, "Instructor"),
        (ROLE_ADMIN, "Administrator"),
    ]

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="staff_profile",
    )
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)
    staff_number = models.CharField(max_length=24, unique=True)
    display_name = models.CharField(max_length=100)
    department = models.CharField(max_length=80, default="Computer Science")

    def __str__(self):
        return f"{self.staff_number} — {self.display_name} ({self.role})"


class Course(models.Model):
    code = models.CharField(max_length=16, unique=True)
    title = models.CharField(max_length=160)
    department = models.CharField(max_length=64)
    section = models.CharField(max_length=12, default="01")
    instructor = models.CharField(max_length=100)
    credits = models.PositiveSmallIntegerField(default=3)
    seat_capacity = models.PositiveSmallIntegerField()
    seats_remaining = models.PositiveSmallIntegerField()
    prerequisite_codes = models.JSONField(default=list, blank=True)
    registration_open = models.BooleanField(default=True)
    schedule_slot = models.CharField(max_length=80, default="Mon/Wed 10:00 AM")
    room = models.CharField(max_length=60, default="Hall B-204")
    category = models.CharField(max_length=40, default="Major Core")

    class Meta:
        ordering = ["code"]
        constraints = [
            models.CheckConstraint(
                condition=Q(seats_remaining__lte=models.F("seat_capacity")),
                name="enrollment_seats_not_over_capacity",
            ),
        ]

    def __str__(self):
        return f"{self.code}-{self.section}: {self.title}"


class Enrollment(models.Model):
    student = models.ForeignKey(
        Student, on_delete=models.CASCADE, related_name="enrollments"
    )
    course = models.ForeignKey(
        Course, on_delete=models.CASCADE, related_name="enrollments"
    )
    attendance_rate = models.PositiveSmallIntegerField(default=94)
    grade_score = models.DecimalField(
        max_digits=5, decimal_places=2, null=True, blank=True
    )
    letter_grade = models.CharField(max_length=4, blank=True, default="")
    grade_published = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["course__code"]
        constraints = [
            models.UniqueConstraint(
                fields=["student", "course"],
                name="unique_student_course_enrollment",
            ),
        ]

    def __str__(self):
        return f"{self.student.student_number} — {self.course.code}"


class TuitionCharge(models.Model):
    student = models.ForeignKey(
        Student, on_delete=models.CASCADE, related_name="tuition_charges"
    )
    term = models.CharField(max_length=40, default="Spring 2027")
    description = models.CharField(max_length=160)
    amount = models.DecimalField(max_digits=9, decimal_places=2)

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return f"{self.student.student_number} — {self.description} ({self.amount})"


class TuitionPayment(models.Model):
    student = models.ForeignKey(
        Student, on_delete=models.CASCADE, related_name="tuition_payments"
    )
    term = models.CharField(max_length=40, default="Spring 2027")
    amount = models.DecimalField(max_digits=9, decimal_places=2)
    method = models.CharField(max_length=40, default="Card (Demo)")
    reference = models.CharField(max_length=40)
    status = models.CharField(max_length=40, default="Recorded (Demo)")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return f"{self.reference} — {self.amount}"


class AcademicRecord(models.Model):
    student = models.ForeignKey(
        Student, on_delete=models.CASCADE, related_name="academic_records"
    )
    term = models.CharField(max_length=40)
    course_code = models.CharField(max_length=16)
    course_title = models.CharField(max_length=160)
    category = models.CharField(max_length=40, default="Major Core")
    credits = models.PositiveSmallIntegerField(default=3)
    letter_grade = models.CharField(max_length=4)
    grade_points = models.DecimalField(max_digits=3, decimal_places=2)

    class Meta:
        ordering = ["-term", "course_code"]

    def __str__(self):
        return f"{self.student.student_number} — {self.course_code} ({self.letter_grade})"


class Announcement(models.Model):
    course = models.ForeignKey(
        Course, null=True, blank=True, on_delete=models.SET_NULL, related_name="announcements"
    )
    author_name = models.CharField(max_length=100)
    title = models.CharField(max_length=160)
    body = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return self.title
