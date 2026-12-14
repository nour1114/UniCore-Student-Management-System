import json
import logging

from django.conf import settings
from django.contrib.auth import authenticate, login, logout
from django.db import DatabaseError, connection
from django.http import JsonResponse
from django.middleware.csrf import get_token
from django.shortcuts import render
from django.views.decorators.csrf import csrf_protect, ensure_csrf_cookie
from django.views.decorators.http import require_GET, require_POST
from rest_framework import serializers, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import Course, Enrollment, Student
from .services import EnrollmentError, enroll_student


logger = logging.getLogger(__name__)


def home(request):
    return render(request, "index.html")


def _student_for_user(user):
    try:
        return user.student_profile
    except Student.DoesNotExist:
        return None


@require_GET
@ensure_csrf_cookie
def csrf_token(request):
    return JsonResponse({"csrfToken": get_token(request)})


@require_GET
def auth_session(request):
    if not request.user.is_authenticated:
        return JsonResponse({"authenticated": False, "demo_mode": settings.DEBUG})
    student = _student_for_user(request.user)
    if student is None:
        return JsonResponse(
            {"code": "student_account_required", "detail": "This account is not linked to a student."},
            status=403,
        )
    return JsonResponse(
        {
            "authenticated": True,
            "demo_mode": settings.DEBUG,
            "student": {
                "display_name": student.display_name,
                "student_number": student.student_number,
            },
        }
    )


@csrf_protect
@require_POST
def demo_sign_in(request):
    if not settings.DEBUG:
        return JsonResponse({"detail": "Demo sign-in is disabled."}, status=404)
    student = (
        Student.objects.select_related("user")
        .filter(student_number="DEMO-1001", user__isnull=False)
        .first()
    )
    if student is None:
        return JsonResponse(
            {"detail": "Demo student account is not ready."}, status=503
        )
    login(request, student.user)
    return JsonResponse(
        {
            "authenticated": True,
            "demo_mode": True,
            "student": {
                "display_name": student.display_name,
                "student_number": student.student_number,
            },
        }
    )


@csrf_protect
@require_POST
def sign_in(request):
    try:
        credentials = json.loads(request.body or "{}")
    except (json.JSONDecodeError, UnicodeDecodeError):
        return JsonResponse(
            {"detail": "Enter a valid username and password."}, status=400
        )
    if not isinstance(credentials, dict):
        return JsonResponse(
            {"detail": "Enter a valid username and password."}, status=400
        )
    username = credentials.get("username")
    password = credentials.get("password")
    if not isinstance(username, str) or not isinstance(password, str):
        return JsonResponse(
            {"detail": "Enter your student username and password."}, status=400
        )
    user = authenticate(request, username=username, password=password)
    if user is None or not Student.objects.filter(user=user).exists():
        return JsonResponse(
            {"detail": "The username or password was not recognized."}, status=401
        )
    login(request, user)
    student = _student_for_user(user)
    return JsonResponse(
        {
            "authenticated": True,
            "student": {
                "display_name": student.display_name,
                "student_number": student.student_number,
            },
        }
    )


@csrf_protect
@require_POST
def sign_out(request):
    if not request.user.is_authenticated:
        return JsonResponse({"detail": "Sign in is required."}, status=401)
    logout(request)
    return JsonResponse({"authenticated": False})


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def course_list(request):
    student = _student_for_user(request.user)
    if student is None:
        return Response(
            {"code": "student_account_required", "detail": "This account is not linked to a student."},
            status=status.HTTP_403_FORBIDDEN,
        )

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
@permission_classes([IsAuthenticated])
def schedule(request):
    student = _student_for_user(request.user)
    if student is None:
        return Response(
            {"code": "student_account_required", "detail": "This account is not linked to a student."},
            status=status.HTTP_403_FORBIDDEN,
        )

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
    course_id = serializers.IntegerField(min_value=1)


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def create_enrollment(request):
    serializer = EnrollmentRequestSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    student = _student_for_user(request.user)
    if student is None:
        return Response(
            {"code": "student_account_required", "detail": "This account is not linked to a student."},
            status=status.HTTP_403_FORBIDDEN,
        )

    try:
        enrollment, course = enroll_student(
            student_id=student.pk, course_id=serializer.validated_data["course_id"]
        )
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
