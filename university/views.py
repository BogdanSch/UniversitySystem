from django.core.cache import cache
from django.db import transaction
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Student, Course, Grade
from .serializers import StudentSerializer, CourseSerializer, GradeSerializer

COURSE_CACHE = "course_list"
GRADE_CACHE = "grade_list"
CACHE_TTL = 60

class CourseViewSet(viewsets.ModelViewSet):
    queryset = Course.objects.select_related("teacher").all()
    serializer_class = CourseSerializer

    def list(self, request, *args, **kwargs):
        cached = cache.get(COURSE_CACHE)
        if cached is not None:
            return Response({"source": "cache", "results": cached})

        data = self.get_serializer(self.get_queryset(), many=True).data
        cache.set(COURSE_CACHE, data, CACHE_TTL)
        return Response({"source": "database", "results": data})

    def perform_create(self, serializer):
        serializer.save()
        cache.delete(COURSE_CACHE)

    def perform_update(self, serializer):
        serializer.save()
        cache.delete(COURSE_CACHE)

    def perform_destroy(self, instance):
        instance.delete()
        cache.delete(COURSE_CACHE)


class StudentViewSet(viewsets.ModelViewSet):
    queryset = Student.objects.all()
    serializer_class = StudentSerializer

    @action(detail=True, methods=["get"])
    def grades(self, request, pk=None):
        student = self.get_object()
        return Response(GradeSerializer(student.grades.all(), many=True).data)


class GradeViewSet(viewsets.ModelViewSet):
    queryset = Grade.objects.select_related("student", "course").all()
    serializer_class = GradeSerializer

    def list(self, request, *args, **kwargs):
        cached = cache.get(GRADE_CACHE)
        if cached is not None:
            return Response({"source": "cache", "results": cached})

        data = self.get_serializer(self.get_queryset(), many=True).data
        cache.set(GRADE_CACHE, data, CACHE_TTL)
        return Response({"source": "database", "results": data})

    def perform_create(self, serializer):
        serializer.save()
        cache.delete(GRADE_CACHE)

    def perform_update(self, serializer):
        serializer.save()
        cache.delete(GRADE_CACHE)

    def perform_destroy(self, instance):
        instance.delete()
        cache.delete(GRADE_CACHE)

    @action(detail=False, methods=["post"])
    def bulk_update(self, request):
        # update many grades in one go. either all of them apply or none -
        # that's the whole point of wrapping it in atomic()
        items = request.data.get("items", [])
        if not items:
            return Response({"detail": "No items provided."},
                            status=status.HTTP_400_BAD_REQUEST)
        try:
            with transaction.atomic():
                for item in items:
                    grade = Grade.objects.select_for_update().get(pk=item["id"])
                    grade.value = item["value"]
                    grade.full_clean()
                    grade.save()
        except Exception as exc:
            return Response({"detail": f"Rolled back, nothing changed: {exc}"},
                            status=status.HTTP_400_BAD_REQUEST)

        cache.delete(GRADE_CACHE)
        return Response({"detail": f"Updated {len(items)} grades."})

    @action(detail=False, methods=["post"])
    def bulk_delete(self, request):
        ids = request.data.get("ids", [])
        if not ids:
            return Response({"detail": "No ids provided."},
                            status=status.HTTP_400_BAD_REQUEST)

        with transaction.atomic():
            deleted, _ = Grade.objects.filter(pk__in=ids).delete()

        cache.delete(GRADE_CACHE)
        return Response({"detail": f"Deleted {deleted} grades."})
