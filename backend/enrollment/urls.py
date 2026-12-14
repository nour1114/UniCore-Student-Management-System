from django.urls import path

from . import views


urlpatterns = [
    path("auth/csrf/", views.csrf_token, name="csrf-token"),
    path("auth/session/", views.auth_session, name="auth-session"),
    path("auth/login/", views.sign_in, name="sign-in"),
    path("auth/demo-login/", views.demo_sign_in, name="demo-sign-in"),
    path("auth/logout/", views.sign_out, name="sign-out"),
    path("courses/", views.course_list, name="course-list"),
    path("schedule/", views.schedule, name="schedule"),
    path("enrollments/", views.create_enrollment, name="create-enrollment"),
    path("student/dashboard/", views.student_dashboard, name="student-dashboard"),
    path("student/tuition/", views.student_tuition, name="student-tuition"),
    path("student/tuition/pay/", views.student_tuition_pay, name="student-tuition-pay"),
    path("student/progress/", views.student_progress, name="student-progress"),
    path("instructor/dashboard/", views.instructor_dashboard, name="instructor-dashboard"),
    path("instructor/attendance/", views.instructor_update_attendance, name="instructor-attendance"),
    path("instructor/grades/", views.instructor_update_grade, name="instructor-grades"),
    path("instructor/announcements/", views.instructor_create_announcement, name="instructor-announcements"),
    path("admin-portal/overview/", views.admin_portal_overview, name="admin-portal-overview"),
    path("admin-portal/courses/<int:course_id>/", views.admin_portal_update_course, name="admin-portal-update-course"),
    path("admin-portal/grades/<int:enrollment_id>/publish/", views.admin_portal_publish_grade, name="admin-portal-publish-grade"),
    path("health/", views.health, name="health"),
]
