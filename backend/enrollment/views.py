import logging

from django.db import DatabaseError, connection
from django.shortcuts import render
from rest_framework import serializers, status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from .models import Course, Enrollment, Student
from .services import EnrollmentError, enroll_student


logger = logging.getLogger(__name__)
DEMO_STUDENT_NUMBER = "DEMO-1001"


def home(request):
    return render(request, "index.html")


def _student_from_param(raw_student_id):
    if not raw_student_id:
        return None, Response(
            {"code": "student_id_required", "detail": "A student_id is required."},
            status=status.HTTP_400_BAD_REQUEST,
        )
    try:
        return Student.objects.get(pk=int(raw_student_id)), None
    except (TypeError, ValueError):
        return None, Response(
            {"code": "invalid_student_id", "detail": "student_id must be an integer."},
            status=status.HTTP_400_BAD_REQUEST,
        )
    except Student.DoesNotExist:
        return None, Response(
            {"code": "student_not_found", "detail": "Student was not found."},
            status=status.HTTP_404_NOT_FOUND,
        )


@api_view(["GET"])
def demo_student(request):
    try:
        student = Student.objects.get(student_number=DEMO_STUDENT_NUMBER)
    except Student.DoesNotExist:
        return Response(
            {
                "code": "demo_data_missing",
                "detail": "Run the seed_demo command to load the demo student.",
            },
            status=status.HTTP_503_SERVICE_UNAVAILABLE,
        )
    return Response(
        {
            "id": student.pk,
            "student_number": student.student_number,
            "display_name": student.display_name,
        }
    )


@api_view(["GET"])
def course_list(request):
    student, error = _student_from_param(request.query_params.get("student_id"))
    if error:
        return error

    enrolled_ids = set(
        Enrollment.objects.filter(student=student).values_list("course_id", flat=True)
    )
    completed = set(student.completed_courses)
    courses = []
    for course in Course.objects.all():
        missing = sorted(set(course.prerequisite_codes) - completed)
        is_enrolled = course.pk in enrolled_ids
        if is_enrolled:
            message = "Already on your schedule"
        elif not course.registration_open:
            message = "Registration is closed"
        elif missing:
            message = f"Missing prerequisites: {', '.join(missing)}"
        elif course.seats_remaining == 0:
            message = "Course is full"
        else:
            message = "Eligible to enroll"
        courses.append(
            {
                "id": course.pk,
                "code": course.code,
                "title": course.title,
                "department": course.department,
                "section": course.section,
                "instructor": course.instructor,
                "credits": course.credits,
                "seat_capacity": course.seat_capacity,
                "seats_remaining": course.seats_remaining,
                "prerequisite_codes": course.prerequisite_codes,
                "missing_prerequisites": missing,
                "registration_open": course.registration_open,
                "is_enrolled": is_enrolled,
                "can_enroll": (
                    not is_enrolled
                    and course.registration_open
                    and not missing
                    and course.seats_remaining > 0
                ),
                "status_message": message,
            }
        )
    return Response({"courses": courses})


@api_view(["GET"])
def schedule(request):
    student, error = _student_from_param(request.query_params.get("student_id"))
    if error:
        return error

    enrollments = (
        Enrollment.objects.filter(student=student)
        .select_related("course")
        .order_by("course__code")
    )
    return Response(
        {
            "courses": [
                {
                    "enrollment_id": item.pk,
                    "course_id": item.course_id,
                    "code": item.course.code,
                    "title": item.course.title,
                    "section": item.course.section,
                    "credits": item.course.credits,
                }
                for item in enrollments
            ]
        }
    )


class EnrollmentRequestSerializer(serializers.Serializer):
    student_id = serializers.IntegerField(min_value=1)
    course_id = serializers.IntegerField(min_value=1)


@api_view(["POST"])
def create_enrollment(request):
    serializer = EnrollmentRequestSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    try:
        enrollment, course = enroll_student(**serializer.validated_data)
    except EnrollmentError as exc:
        payload = {"code": exc.code, "detail": exc.detail}
        payload.update(exc.extra)
        return Response(payload, status=exc.status_code)
    except DatabaseError:
        logger.exception("Enrollment transaction failed; transaction was rolled back.")
        return Response(
            {
                "code": "enrollment_failed",
                "detail": "Enrollment could not be completed. No seat was reserved.",
            },
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

    logger.info(
        "Enrollment confirmed student_id=%s course=%s",
        enrollment.student_id,
        course.code,
    )
    return Response(
        {
            "id": enrollment.pk,
            "course_id": course.pk,
            "course_code": course.code,
            "seats_remaining": course.seats_remaining,
            "detail": "Enrollment confirmed.",
        },
        status=status.HTTP_201_CREATED,
    )


@api_view(["GET"])
def health(request):
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
        return Response({"status": "ok", "database": "ok"})
    except DatabaseError:
        logger.exception("Health check could not reach the database.")
        return Response(
            {"status": "unavailable", "database": "unavailable"},
            status=status.HTTP_503_SERVICE_UNAVAILABLE,
        )
