from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    CodingProgressView,
    CodingQuestionViewSet,
    CodingSubmissionViewSet,
    CodingTopicViewSet,
)

router = DefaultRouter()
router.register("topics", CodingTopicViewSet, basename="coding-topic")
router.register("questions", CodingQuestionViewSet, basename="coding-question")
router.register("submissions", CodingSubmissionViewSet, basename="coding-submission")

urlpatterns = [
    path("progress/", CodingProgressView.as_view(), name="coding-progress"),
    path("", include(router.urls)),
]
