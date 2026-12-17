from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import ResumeTemplateViewSet, ResumeViewSet

router = DefaultRouter()
router.register("templates", ResumeTemplateViewSet, basename="resume-template")
router.register("", ResumeViewSet, basename="resume")

urlpatterns = [
    path("", include(router.urls)),
]
