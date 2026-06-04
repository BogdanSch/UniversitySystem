from django.contrib import admin
from .models import Student, Teacher, Course, Lesson, Grade

admin.site.register([Student, Teacher, Course, Lesson, Grade])
