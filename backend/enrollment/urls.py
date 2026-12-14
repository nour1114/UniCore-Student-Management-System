from django.urls import path

from . import views


urlpatterns = [
    path("demo-student/", views.demo_student, name="demo-student"),
    path("courses/", views.course_list, name="course-list"),
    path("schedule/", views.schedule, name="schedule"),
    path("enrollments/", views.create_enrollment, name="create-enrollment"),
    path("health/", views.health, name="health"),
]
