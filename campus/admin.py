from django.contrib import admin
from .models import AcademicGroup, Course, Department, StudentProfile

@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    search_fields = ("name","description")

@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ("title","department")
    list_filter = ("department",)
    search_fields = ("title","description")

@admin.register(StudentProfile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ("user","academic_group")
    filter_horizontal = ("courses",)

admin.site.register(AcademicGroup)

