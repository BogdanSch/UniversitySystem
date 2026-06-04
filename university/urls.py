from rest_framework.routers import DefaultRouter
from .views import CourseViewSet, StudentViewSet, GradeViewSet

router = DefaultRouter()
router.register(r"courses", CourseViewSet, basename="course")
router.register(r"students", StudentViewSet, basename="student")
router.register(r"grades", GradeViewSet, basename="grade")

urlpatterns = router.urls
