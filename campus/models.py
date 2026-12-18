from django.conf import settings
from django.db import models

class Department(models.Model):
    name = models.CharField("Факультет", max_length=200, unique=True)
    description = models.TextField("Описание", blank=True)
    def __str__(self):
        return self.name

class AcademicGroup(models.Model):
    name = models.CharField("Группа", max_length=50, unique=True)
    department = models.ForeignKey(Department, verbose_name="Факультет", related_name="groups", on_delete=models.PROTECT)
    def __str__(self):
        return self.name

class Course(models.Model):
    title = models.CharField("Название", max_length=200)
    department = models.ForeignKey(Department, related_name="courses", verbose_name="Факультет", on_delete=models.PROTECT)
    description = models.TextField("Описание", blank=True)
    def __str__(self):
        return self.title

class StudentProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="student_profile")
    academic_group = models.ForeignKey(AcademicGroup, null=True, blank=True, on_delete=models.SET_NULL, related_name="students")
    courses = models.ManyToManyField(Course, blank=True, related_name="students")
    def __str__(self):
        return self.user.username

