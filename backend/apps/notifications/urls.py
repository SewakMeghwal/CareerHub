from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import DeviceTokenRegisterView, NotificationViewSet

router = DefaultRouter()
router.register("", NotificationViewSet, basename="notification")

urlpatterns = [
    path("device-token/", DeviceTokenRegisterView.as_view(), name="device-token-register"),
    path("", include(router.urls)),
]
