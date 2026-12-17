from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    CourseCategoryViewSet,
    CourseViewSet,
    LessonViewSet,
    QuestionAdminViewSet,
    QuizViewSet,
)

router = DefaultRouter()
router.register("categories", CourseCategoryViewSet, basename="course-category")
router.register("lessons", LessonViewSet, basename="lesson")
router.register("quizzes", QuizViewSet, basename="quiz")
router.register("quiz-questions", QuestionAdminViewSet, basename="quiz-question")
router.register("", CourseViewSet, basename="course")

urlpatterns = [
    path("", include(router.urls)),
]
