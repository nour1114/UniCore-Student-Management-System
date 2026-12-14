from django.contrib import admin

from .models import Course, Enrollment, Student


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ("student_number", "display_name", "user")
    search_fields = ("student_number", "display_name", "user__username")
    autocomplete_fields = ("user",)


admin.site.register(Course)
admin.site.register(Enrollment)
