from django.urls import path

from .views import AICareerAssistantView, AIStatusView

urlpatterns = [
    path("status/", AIStatusView.as_view(), name="ai-status"),
    path("assistant/", AICareerAssistantView.as_view(), name="ai-assistant"),
]
