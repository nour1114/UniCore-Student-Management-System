from django.db import IntegrityError, transaction
from django.db.models import F

from .models import Course, Enrollment, Student


class EnrollmentError(Exception):
    code = "enrollment_error"
    status_code = 409

    def __init__(self, detail, **extra):
        super().__init__(detail)
        self.detail = detail
        self.extra = extra


class EnrollmentNotFound(EnrollmentError):
    code = "not_found"
    status_code = 404


class RegistrationClosed(EnrollmentError):
    code = "registration_closed"


class PrerequisitesNotMet(EnrollmentError):
    code = "prerequisites_not_met"


class AlreadyEnrolled(EnrollmentError):
    code = "already_enrolled"


class CourseFull(EnrollmentError):
    code = "course_full"


def enroll_student(student_id, course_id):
    try:
        with transaction.atomic():
            try:
                student = Student.objects.get(pk=student_id)
                course = Course.objects.select_for_update().get(pk=course_id)
            except (Student.DoesNotExist, Course.DoesNotExist) as exc:
                raise EnrollmentNotFound("Student or course was not found.") from exc

            if not course.registration_open:
                raise RegistrationClosed("Registration is closed for this course.")

            missing = sorted(set(course.prerequisite_codes) - set(student.completed_courses))
            if missing:
                raise PrerequisitesNotMet(
                    "Complete the listed prerequisites before enrolling.",
                    missing_prerequisites=missing,
                )

            if Enrollment.objects.filter(student=student, course=course).exists():
                raise AlreadyEnrolled("You are already enrolled in this course.")

            updated = Course.objects.filter(
                pk=course.pk,
                registration_open=True,
                seats_remaining__gt=0,
            ).update(seats_remaining=F("seats_remaining") - 1)

            if not updated:
                course.refresh_from_db()
                if not course.registration_open:
                    raise RegistrationClosed("Registration is closed for this course.")
                raise CourseFull("This course has no seats remaining.")

            try:
                enrollment = Enrollment.objects.create(student=student, course=course)
            except IntegrityError as exc:
                raise AlreadyEnrolled("You are already enrolled in this course.") from exc

            course.refresh_from_db()
            return enrollment, course
    except IntegrityError as exc:
        # The unique constraint is the final guard against simultaneous duplicate requests.
        raise AlreadyEnrolled("You are already enrolled in this course.") from exc
