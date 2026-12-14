from django.contrib import admin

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


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ("student_number", "display_name", "program", "standing", "user")
    search_fields = ("student_number", "display_name", "user__username")
    autocomplete_fields = ("user",)


@admin.register(StaffProfile)
class StaffProfileAdmin(admin.ModelAdmin):
    list_display = ("staff_number", "display_name", "role", "department", "user")
    list_filter = ("role", "department")
    search_fields = ("staff_number", "display_name", "user__username")


admin.site.register(Course)
admin.site.register(Enrollment)
admin.site.register(TuitionCharge)
admin.site.register(TuitionPayment)
admin.site.register(AcademicRecord)
admin.site.register(Announcement)
