from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import CompanyViewSet, JobCategoryViewSet, JobViewSet

router = DefaultRouter()
router.register("companies", CompanyViewSet, basename="company")
router.register("categories", JobCategoryViewSet, basename="job-category")
router.register("", JobViewSet, basename="job")

urlpatterns = [
    path("", include(router.urls)),
]
