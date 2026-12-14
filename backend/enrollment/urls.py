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
    path("health/", views.health, name="health"),
]
