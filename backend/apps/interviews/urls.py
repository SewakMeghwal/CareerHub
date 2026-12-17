from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import InterviewBankViewSet, InterviewSessionViewSet

router = DefaultRouter()
router.register("bank", InterviewBankViewSet, basename="interview-bank")
router.register("", InterviewSessionViewSet, basename="interview")

urlpatterns = [
    path("", include(router.urls)),
]
