from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    AdminPlatformAnalyticsView,
    AdminUserManagementViewSet,
    CareerDashboardView,
)

router = DefaultRouter()
router.register("admin/users", AdminUserManagementViewSet, basename="admin-users")

urlpatterns = [
    path("dashboard/", CareerDashboardView.as_view(), name="career-dashboard"),
    path("admin/", AdminPlatformAnalyticsView.as_view(), name="admin-analytics"),
    path("", include(router.urls)),
]
