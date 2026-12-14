from django.db import models
from django.db.models import Q
from django.conf import settings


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

    def __str__(self):
        return f"{self.student_number} — {self.display_name}"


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
