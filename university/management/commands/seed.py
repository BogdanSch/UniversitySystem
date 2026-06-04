from datetime import date
from django.core.management.base import BaseCommand
from django.db import transaction
from university.models import Student, Teacher, Course, Lesson, Grade


class Command(BaseCommand):
    help = "Fill the database with some demo data to play with."

    @transaction.atomic
    def handle(self, *args, **options):
        # wipe first so we can re-run the command without duplicates
        Grade.objects.all().delete()
        Lesson.objects.all().delete()
        Course.objects.all().delete()
        Student.objects.all().delete()
        Teacher.objects.all().delete()

        koval = Teacher.objects.create(
            first_name="Olena", last_name="Koval",
            email="koval@uni.edu", department="Computer Science",
        )
        petrenko = Teacher.objects.create(
            first_name="Ivan", last_name="Petrenko",
            email="petrenko@uni.edu", department="Mathematics",
        )

        db = Course.objects.create(title="Databases", code="CS201", credits=6, teacher=koval)
        algo = Course.objects.create(title="Algorithms", code="CS202", credits=5, teacher=koval)
        Course.objects.create(title="Linear Algebra", code="MA101", credits=4, teacher=petrenko)

        Lesson.objects.create(course=db, topic="ER models", date=date(2026, 2, 10), classroom="A-101")
        Lesson.objects.create(course=db, topic="SQL joins", date=date(2026, 2, 17), classroom="A-101")
        Lesson.objects.create(course=algo, topic="Sorting", date=date(2026, 2, 12), classroom="B-205")

        maria = Student.objects.create(
            first_name="Maria", last_name="Shevchenko",
            email="maria@stud.edu", enrollment_year=2024,
        )
        andrii = Student.objects.create(
            first_name="Andrii", last_name="Bondar",
            email="andrii@stud.edu", enrollment_year=2024,
        )

        Grade.objects.create(student=maria, course=db, value=88)
        Grade.objects.create(student=maria, course=algo, value=72)
        Grade.objects.create(student=andrii, course=db, value=95)

        self.stdout.write(self.style.SUCCESS("Demo data created."))
