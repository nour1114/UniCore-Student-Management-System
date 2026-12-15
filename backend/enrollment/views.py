import json
import logging
from decimal import Decimal, InvalidOperation

from django.conf import settings
from django.contrib.auth import authenticate, login, logout
from django.db import DatabaseError, connection
from django.db.models import Sum
from django.http import JsonResponse
from django.middleware.csrf import get_token
from django.shortcuts import get_object_or_404, render
from django.utils.crypto import get_random_string
from django.views.decorators.csrf import csrf_protect, ensure_csrf_cookie
from django.views.decorators.http import require_GET, require_POST
from rest_framework import serializers, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import (
    AcademicRecord,
    Announcement,
    Course,
    Enrollment,
    StaffProfile,
    Student,
    TuitionCharge,
    TuitionPayment,
)
from .services import EnrollmentError, enroll_student


logger = logging.getLogger(__name__)


def home(request):
    return render(request, "index.html")


def _student_for_user(user):
    try:
        return user.student_profile
    except Student.DoesNotExist:
        return None


def _staff_for_user(user):
    try:
        return user.staff_profile
    except StaffProfile.DoesNotExist:
        return None


def _session_payload(user):
    student = _student_for_user(user)
    if student is not None:
        return {
            "authenticated": True,
            "demo_mode": settings.DEBUG,
            "role": "student",
            "student": {
                "display_name": student.display_name,
                "student_number": student.student_number,
                "program": student.program,
                "standing": student.standing,
            },
        }
    staff = _staff_for_user(user)
    if staff is not None:
        return {
            "authenticated": True,
            "demo_mode": settings.DEBUG,
            "role": staff.role,
            "staff": {
                "display_name": staff.display_name,
                "staff_number": staff.staff_number,
                "department": staff.department,
                "role": staff.role,
            },
        }
    return None


def _letter_grade_for_score(score):
    value = float(score)
    if value >= 93:
        return "A"
    if value >= 90:
        return "A-"
    if value >= 87:
        return "B+"
    if value >= 83:
        return "B"
    if value >= 80:
        return "B-"
    if value >= 77:
        return "C+"
    if value >= 73:
        return "C"
    if value >= 70:
        return "C-"
    if value >= 60:
        return "D"
    return "F"


@require_GET
@ensure_csrf_cookie
def csrf_token(request):
    return JsonResponse({"csrfToken": get_token(request)})


@require_GET
def auth_session(request):
    if not request.user.is_authenticated:
        return JsonResponse({"authenticated": False, "demo_mode": settings.DEBUG})
    payload = _session_payload(request.user)
    if payload is None:
        return JsonResponse(
            {
                "code": "student_account_required",
                "detail": "This account is not linked to a UniCore profile.",
            },
            status=403,
        )
    return JsonResponse(payload)


@csrf_protect
@require_POST
def demo_sign_in(request):
    if not settings.DEBUG:
        return JsonResponse({"detail": "Demo sign-in is disabled."}, status=404)
    role = "student"
    if request.body:
        try:
            body = json.loads(request.body)
            if isinstance(body, dict) and body.get("role") in {
                "student",
                "instructor",
                "admin",
            }:
                role = body["role"]
        except (json.JSONDecodeError, UnicodeDecodeError):
            pass

    if role == "student":
        profile = (
            Student.objects.select_related("user")
            .filter(student_number="DEMO-1001", user__isnull=False)
            .first()
        )
        user = profile.user if profile else None
    else:
        profile = (
            StaffProfile.objects.select_related("user")
            .filter(role=role, user__isnull=False)
            .first()
        )
        user = profile.user if profile else None

    if user is None:
        return JsonResponse(
            {"detail": "Demo account is not ready."}, status=503
        )
    login(request, user)
    return JsonResponse(_session_payload(user))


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
            {"detail": "Enter your username and password."}, status=400
        )
    user = authenticate(request, username=username, password=password)
    if user is None:
        logger.warning("Failed sign-in attempt.")
        return JsonResponse(
            {"detail": "The username or password was not recognized."}, status=401
        )
    payload = _session_payload(user)
    if payload is None:
        return JsonResponse(
            {"detail": "The username or password was not recognized."}, status=401
        )
    login(request, user)
    return JsonResponse(payload)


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
            {
                "code": "student_account_required",
                "detail": "This account is not linked to a student.",
            },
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
                "schedule_slot": course.schedule_slot,
                "room": course.room,
                "category": course.category,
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
            {
                "code": "student_account_required",
                "detail": "This account is not linked to a student.",
            },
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
                    "instructor": item.course.instructor,
                    "schedule_slot": item.course.schedule_slot,
                    "room": item.course.room,
                    "attendance_rate": item.attendance_rate,
                    "letter_grade": item.letter_grade or "In Progress",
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
            {
                "code": "student_account_required",
                "detail": "This account is not linked to a student.",
            },
            status=status.HTTP_403_FORBIDDEN,
        )

    try:
        enrollment, course = enroll_student(
            student_id=student.pk, course_id=serializer.validated_data["course_id"]
        )
    except EnrollmentError as exc:
        logger.info("Enrollment rejected code=%s", exc.code)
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

    logger.info("Enrollment confirmed course=%s", course.code)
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


def _tuition_totals(student):
    total_billed = (
        TuitionCharge.objects.filter(student=student).aggregate(total=Sum("amount"))[
            "total"
        ]
        or Decimal("0.00")
    )
    total_paid = (
        TuitionPayment.objects.filter(student=student).aggregate(total=Sum("amount"))[
            "total"
        ]
        or Decimal("0.00")
    )
    balance_due = max(Decimal("0.00"), total_billed - total_paid)
    return total_billed, total_paid, balance_due


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def student_dashboard(request):
    student = _student_for_user(request.user)
    if student is None:
        return Response(
            {
                "code": "student_account_required",
                "detail": "Student account required.",
            },
            status=status.HTTP_403_FORBIDDEN,
        )

    enrollments = list(
        Enrollment.objects.filter(student=student)
        .select_related("course")
        .order_by("course__code")
    )
    total_billed, total_paid, balance_due = _tuition_totals(student)
    enrolled_credits = sum(item.course.credits for item in enrollments)
    completion_pct = (
        round((student.credits_completed / student.credits_required) * 100)
        if student.credits_required
        else 0
    )
    announcements = [
        {
            "id": item.pk,
            "title": item.title,
            "body": item.body,
            "author_name": item.author_name,
            "course_code": item.course.code if item.course else "Campus",
        }
        for item in Announcement.objects.select_related("course")[:6]
    ]
    return Response(
        {
            "student": {
                "display_name": student.display_name,
                "student_number": student.student_number,
                "program": student.program,
                "standing": student.standing,
                "gpa": float(student.gpa),
                "advisor_name": student.advisor_name,
                "academic_status": student.academic_status,
                "credits_completed": student.credits_completed,
                "credits_required": student.credits_required,
                "completion_pct": min(100, completion_pct),
            },
            "summary": {
                "enrolled_courses": len(enrollments),
                "enrolled_credits": enrolled_credits,
                "balance_due": float(balance_due),
                "total_billed": float(total_billed),
                "total_paid": float(total_paid),
            },
            "enrolled_courses": [
                {
                    "enrollment_id": item.pk,
                    "code": item.course.code,
                    "title": item.course.title,
                    "section": item.course.section,
                    "instructor": item.course.instructor,
                    "credits": item.course.credits,
                    "schedule_slot": item.course.schedule_slot,
                    "room": item.course.room,
                    "attendance_rate": item.attendance_rate,
                    "letter_grade": item.letter_grade or "In Progress",
                }
                for item in enrollments
            ],
            "announcements": announcements,
        }
    )


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def student_tuition(request):
    student = _student_for_user(request.user)
    if student is None:
        return Response(
            {
                "code": "student_account_required",
                "detail": "Student account required.",
            },
            status=status.HTTP_403_FORBIDDEN,
        )

    total_billed, total_paid, balance_due = _tuition_totals(student)
    charges = [
        {
            "id": item.pk,
            "term": item.term,
            "description": item.description,
            "amount": float(item.amount),
        }
        for item in TuitionCharge.objects.filter(student=student)
    ]
    payments = [
        {
            "id": item.pk,
            "term": item.term,
            "amount": float(item.amount),
            "method": item.method,
            "reference": item.reference,
            "status": item.status,
            "created_at": item.created_at.strftime("%b %d, %Y"),
        }
        for item in TuitionPayment.objects.filter(student=student)
    ]
    installments = [
        {
            "label": "Installment #1",
            "due_date": "Jan 15, 2027",
            "amount": 1725.0,
            "status": "Paid",
        },
        {
            "label": "Installment #2",
            "due_date": "Mar 15, 2027",
            "amount": float(balance_due),
            "status": "Paid" if balance_due == 0 else "Due",
        },
        {
            "label": "Installment #3",
            "due_date": "May 01, 2027",
            "amount": 0.0,
            "status": "Cleared" if balance_due == 0 else "Scheduled",
        },
    ]
    return Response(
        {
            "summary": {
                "total_billed": float(total_billed),
                "total_paid": float(total_paid),
                "balance_due": float(balance_due),
            },
            "charges": charges,
            "payments": payments,
            "installments": installments,
        }
    )


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def student_tuition_pay(request):
    student = _student_for_user(request.user)
    if student is None:
        return Response(
            {
                "code": "student_account_required",
                "detail": "Student account required.",
            },
            status=status.HTTP_403_FORBIDDEN,
        )

    raw_amount = request.data.get("amount")
    method = str(request.data.get("method") or "Card").strip()[:30]
    try:
        amount = Decimal(str(raw_amount)).quantize(Decimal("0.01"))
    except (InvalidOperation, TypeError, ValueError):
        return Response(
            {"detail": "Enter a valid positive payment amount."},
            status=status.HTTP_400_BAD_REQUEST,
        )
    if amount <= 0:
        return Response(
            {"detail": "Payment amount must be greater than zero."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    _, _, balance_due = _tuition_totals(student)
    if balance_due <= 0:
        return Response(
            {"detail": "Your balance is already paid in full."},
            status=status.HTTP_409_CONFLICT,
        )
    if amount > balance_due:
        return Response(
            {"detail": f"Amount exceeds remaining balance (${balance_due:.2f})."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    payment = TuitionPayment.objects.create(
        student=student,
        term="Spring 2027",
        amount=amount,
        method=f"{method} (Demo)",
        reference=f"UC-DEMO-{get_random_string(6).upper()}",
        status="Recorded (Demo)",
    )
    total_billed, total_paid, new_balance = _tuition_totals(student)
    return Response(
        {
            "detail": f"Demo payment of ${amount:.2f} recorded. No real card was charged.",
            "payment": {
                "id": payment.pk,
                "reference": payment.reference,
                "amount": float(payment.amount),
                "method": payment.method,
                "status": payment.status,
            },
            "summary": {
                "total_billed": float(total_billed),
                "total_paid": float(total_paid),
                "balance_due": float(new_balance),
            },
        },
        status=status.HTTP_201_CREATED,
    )


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def student_progress(request):
    student = _student_for_user(request.user)
    if student is None:
        return Response(
            {
                "code": "student_account_required",
                "detail": "Student account required.",
            },
            status=status.HTTP_403_FORBIDDEN,
        )

    records = list(AcademicRecord.objects.filter(student=student))
    enrollments = list(
        Enrollment.objects.filter(student=student).select_related("course")
    )
    in_progress_credits = sum(item.course.credits for item in enrollments)

    category_targets = {
        "Major Core": 60,
        "Tech Electives": 30,
        "General Education": 30,
    }
    category_earned = {
        "Major Core": 45,
        "Tech Electives": 18,
        "General Education": 21,
    }
    categories = []
    for name, target in category_targets.items():
        earned = category_earned[name]
        categories.append(
            {
                "name": name,
                "earned": earned,
                "required": target,
                "percent": min(100, round((earned / target) * 100)),
            }
        )

    return Response(
        {
            "student": {
                "display_name": student.display_name,
                "student_number": student.student_number,
                "program": student.program,
                "standing": student.standing,
                "gpa": float(student.gpa),
                "advisor_name": student.advisor_name,
                "academic_status": student.academic_status,
                "credits_completed": student.credits_completed,
                "credits_in_progress": in_progress_credits,
                "credits_required": student.credits_required,
                "completion_pct": min(
                    100,
                    round((student.credits_completed / student.credits_required) * 100)
                    if student.credits_required
                    else 0,
                ),
            },
            "categories": categories,
            "records": [
                {
                    "id": item.pk,
                    "term": item.term,
                    "course_code": item.course_code,
                    "course_title": item.course_title,
                    "category": item.category,
                    "credits": item.credits,
                    "letter_grade": item.letter_grade,
                    "grade_points": float(item.grade_points),
                }
                for item in records
            ],
            "current_enrollments": [
                {
                    "code": item.course.code,
                    "title": item.course.title,
                    "category": item.course.category,
                    "credits": item.course.credits,
                    "letter_grade": item.letter_grade or "In Progress",
                }
                for item in enrollments
            ],
        }
    )


def _require_staff(user, allowed_roles):
    staff = _staff_for_user(user)
    if staff is None or staff.role not in allowed_roles:
        return None
    return staff


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def instructor_dashboard(request):
    staff = _require_staff(
        request.user, {StaffProfile.ROLE_INSTRUCTOR, StaffProfile.ROLE_ADMIN}
    )
    if staff is None:
        return Response(
            {"detail": "Instructor access is required."},
            status=status.HTTP_403_FORBIDDEN,
        )

    assigned_courses = list(Course.objects.filter(instructor=staff.display_name))
    if not assigned_courses:
        assigned_courses = list(Course.objects.all()[:2])
    course_ids = [course.pk for course in assigned_courses]
    enrollments = list(
        Enrollment.objects.filter(course_id__in=course_ids)
        .select_related("student", "course")
        .order_by("course__code", "student__student_number")
    )
    avg_attendance = (
        round(sum(item.attendance_rate for item in enrollments) / len(enrollments))
        if enrollments
        else 100
    )
    announcements = [
        {
            "id": item.pk,
            "title": item.title,
            "body": item.body,
            "author_name": item.author_name,
            "course_code": item.course.code if item.course else "Campus",
        }
        for item in Announcement.objects.select_related("course")[:6]
    ]
    return Response(
        {
            "instructor": {
                "display_name": staff.display_name,
                "staff_number": staff.staff_number,
                "department": staff.department,
            },
            "summary": {
                "assigned_courses": len(assigned_courses),
                "total_students": len(enrollments),
                "avg_attendance": avg_attendance,
                "unpublished_grades": sum(
                    1 for item in enrollments if not item.grade_published
                ),
            },
            "courses": [
                {
                    "id": course.pk,
                    "code": course.code,
                    "title": course.title,
                    "section": course.section,
                    "schedule_slot": course.schedule_slot,
                    "room": course.room,
                    "enrolled_count": course.seat_capacity - course.seats_remaining,
                    "seat_capacity": course.seat_capacity,
                }
                for course in assigned_courses
            ],
            "roster": [
                {
                    "enrollment_id": item.pk,
                    "course_code": item.course.code,
                    "student_number": item.student.student_number,
                    "student_name": item.student.display_name,
                    "attendance_rate": item.attendance_rate,
                    "grade_score": float(item.grade_score)
                    if item.grade_score is not None
                    else None,
                    "letter_grade": item.letter_grade or "--",
                    "grade_published": item.grade_published,
                }
                for item in enrollments
            ],
            "announcements": announcements,
        }
    )


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def instructor_update_attendance(request):
    staff = _require_staff(
        request.user, {StaffProfile.ROLE_INSTRUCTOR, StaffProfile.ROLE_ADMIN}
    )
    if staff is None:
        return Response(
            {"detail": "Instructor access is required."},
            status=status.HTTP_403_FORBIDDEN,
        )

    enrollment_id = request.data.get("enrollment_id")
    attendance_rate = request.data.get("attendance_rate")
    try:
        rate = int(attendance_rate)
    except (TypeError, ValueError):
        return Response(
            {"detail": "Attendance rate must be an integer between 0 and 100."},
            status=status.HTTP_400_BAD_REQUEST,
        )
    if not 0 <= rate <= 100:
        return Response(
            {"detail": "Attendance rate must be between 0 and 100."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    enrollment = get_object_or_404(Enrollment, pk=enrollment_id)
    enrollment.attendance_rate = rate
    enrollment.save(update_fields=["attendance_rate"])
    return Response(
        {
            "detail": f"Attendance updated to {rate}%.",
            "enrollment_id": enrollment.pk,
            "attendance_rate": enrollment.attendance_rate,
        }
    )


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def instructor_update_grade(request):
    staff = _require_staff(
        request.user, {StaffProfile.ROLE_INSTRUCTOR, StaffProfile.ROLE_ADMIN}
    )
    if staff is None:
        return Response(
            {"detail": "Instructor access is required."},
            status=status.HTTP_403_FORBIDDEN,
        )

    enrollment_id = request.data.get("enrollment_id")
    raw_score = request.data.get("grade_score")
    publish = bool(request.data.get("publish", False))
    try:
        score = Decimal(str(raw_score)).quantize(Decimal("0.01"))
    except (InvalidOperation, TypeError, ValueError):
        return Response(
            {"detail": "Grade score must be a number between 0 and 100."},
            status=status.HTTP_400_BAD_REQUEST,
        )
    if score < 0 or score > 100:
        return Response(
            {"detail": "Grade score must be between 0 and 100."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    enrollment = get_object_or_404(Enrollment, pk=enrollment_id)
    enrollment.grade_score = score
    enrollment.letter_grade = _letter_grade_for_score(score)
    if publish:
        enrollment.grade_published = True
    enrollment.save(update_fields=["grade_score", "letter_grade", "grade_published"])
    return Response(
        {
            "detail": f"Saved grade {enrollment.letter_grade} ({score}).",
            "enrollment_id": enrollment.pk,
            "grade_score": float(enrollment.grade_score),
            "letter_grade": enrollment.letter_grade,
            "grade_published": enrollment.grade_published,
        }
    )


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def instructor_create_announcement(request):
    staff = _require_staff(
        request.user, {StaffProfile.ROLE_INSTRUCTOR, StaffProfile.ROLE_ADMIN}
    )
    if staff is None:
        return Response(
            {"detail": "Instructor access is required."},
            status=status.HTTP_403_FORBIDDEN,
        )

    title = str(request.data.get("title") or "").strip()
    body = str(request.data.get("body") or "").strip()
    course_id = request.data.get("course_id")
    if not title or not body:
        return Response(
            {"detail": "Enter both an announcement title and message."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    course = Course.objects.filter(pk=course_id).first() if course_id else None
    announcement = Announcement.objects.create(
        course=course,
        author_name=staff.display_name,
        title=title[:160],
        body=body,
    )
    return Response(
        {
            "detail": "Announcement posted.",
            "announcement": {
                "id": announcement.pk,
                "title": announcement.title,
                "body": announcement.body,
                "author_name": announcement.author_name,
                "course_code": course.code if course else "Campus",
            },
        },
        status=status.HTTP_201_CREATED,
    )


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def admin_portal_overview(request):
    staff = _require_staff(request.user, {StaffProfile.ROLE_ADMIN})
    if staff is None:
        return Response(
            {"detail": "Administrator access is required."},
            status=status.HTTP_403_FORBIDDEN,
        )

    students = list(Student.objects.all().order_by("student_number"))
    courses = list(Course.objects.all().order_by("code"))
    enrollments = list(
        Enrollment.objects.select_related("student", "course").order_by(
            "course__code", "student__student_number"
        )
    )
    total_capacity = sum(course.seat_capacity for course in courses)
    total_filled = sum(
        course.seat_capacity - course.seats_remaining for course in courses
    )
    fill_rate = round((total_filled / total_capacity) * 100) if total_capacity else 0

    return Response(
        {
            "admin": {
                "display_name": staff.display_name,
                "staff_number": staff.staff_number,
                "department": staff.department,
            },
            "summary": {
                "total_students": len(students),
                "total_courses": len(courses),
                "open_sections": sum(1 for c in courses if c.registration_open),
                "total_enrollments": len(enrollments),
                "seat_fill_rate": fill_rate,
            },
            "students": [
                {
                    "id": item.pk,
                    "student_number": item.student_number,
                    "display_name": item.display_name,
                    "program": item.program,
                    "standing": item.standing,
                    "gpa": float(item.gpa),
                    "credits_completed": item.credits_completed,
                    "academic_status": item.academic_status,
                }
                for item in students
            ],
            "courses": [
                {
                    "id": item.pk,
                    "code": item.code,
                    "title": item.title,
                    "department": item.department,
                    "section": item.section,
                    "instructor": item.instructor,
                    "seat_capacity": item.seat_capacity,
                    "seats_remaining": item.seats_remaining,
                    "registration_open": item.registration_open,
                }
                for item in courses
            ],
            "grade_queue": [
                {
                    "enrollment_id": item.pk,
                    "course_code": item.course.code,
                    "student_number": item.student.student_number,
                    "student_name": item.student.display_name,
                    "attendance_rate": item.attendance_rate,
                    "letter_grade": item.letter_grade or "--",
                    "grade_published": item.grade_published,
                }
                for item in enrollments
            ],
        }
    )


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def admin_portal_update_course(request, course_id):
    staff = _require_staff(request.user, {StaffProfile.ROLE_ADMIN})
    if staff is None:
        return Response(
            {"detail": "Administrator access is required."},
            status=status.HTTP_403_FORBIDDEN,
        )

    course = get_object_or_404(Course, pk=course_id)
    updated_fields = []
    if "registration_open" in request.data:
        course.registration_open = bool(request.data["registration_open"])
        updated_fields.append("registration_open")
    if "instructor" in request.data and str(request.data["instructor"]).strip():
        course.instructor = str(request.data["instructor"]).strip()[:100]
        updated_fields.append("instructor")

    if not updated_fields:
        return Response(
            {"detail": "No valid course updates were provided."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    course.save(update_fields=updated_fields)
    return Response(
        {
            "detail": f"Updated {course.code}.",
            "course": {
                "id": course.pk,
                "code": course.code,
                "instructor": course.instructor,
                "registration_open": course.registration_open,
            },
        }
    )


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def admin_portal_publish_grade(request, enrollment_id):
    staff = _require_staff(request.user, {StaffProfile.ROLE_ADMIN})
    if staff is None:
        return Response(
            {"detail": "Administrator access is required."},
            status=status.HTTP_403_FORBIDDEN,
        )

    enrollment = get_object_or_404(Enrollment, pk=enrollment_id)
    enrollment.grade_published = True
    enrollment.save(update_fields=["grade_published"])
    return Response(
        {
            "detail": f"Published grade for {enrollment.student.display_name} ({enrollment.course.code}).",
            "enrollment_id": enrollment.pk,
            "grade_published": True,
        }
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
