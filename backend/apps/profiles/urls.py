from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    EducationViewSet,
    MyProfileView,
    ProfileSkillsView,
    SkillDetailView,
    WorkExperienceViewSet,
)

router = DefaultRouter()
router.register("education", EducationViewSet, basename="profile-education")
router.register("experience", WorkExperienceViewSet, basename="profile-experience")

urlpatterns = [
    path("me/", MyProfileView.as_view(), name="profile-me"),
    path("skills/", ProfileSkillsView.as_view(), name="profile-skills"),
    path("skills/<uuid:pk>/", SkillDetailView.as_view(), name="profile-skill-detail"),
    path("", include(router.urls)),
]
