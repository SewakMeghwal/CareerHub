from django.urls import path

from apps.courses.views import CertificateDownloadView, CertificateListView, LessonViewSet

urlpatterns = [
    path("lessons/<uuid:pk>/complete/", LessonViewSet.as_view({"post": "complete"}), name="lesson-complete"),
    path("certificates/", CertificateListView.as_view(), name="learning-certificates"),
    path("certificates/<uuid:pk>/download/", CertificateDownloadView.as_view(), name="certificate-download"),
]
