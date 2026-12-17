from django.db.models import Q
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response

from apps.core.permissions import IsRecruiter
from apps.notifications.services import create_notification

from .models import JobApplication
from .serializers import ApplicationStatusUpdateSerializer, JobApplicationSerializer


class JobApplicationViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Job seekers see only their own applications.
    Recruiters see applications for jobs they posted (or companies they own).
    Admins see all applications.
    """

    serializer_class = JobApplicationSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ["status", "job"]
    search_fields = ["job__title", "job__company__name", "applicant__email", "applicant__full_name"]
    ordering_fields = ["created_at", "updated_at", "status"]

    def get_queryset(self):
        user = self.request.user
        base_qs = JobApplication.objects.select_related(
            "job", "job__company", "applicant", "applicant__profile"
        ).prefetch_related("applicant__profile__skills")
        if user.role == "admin":
            return base_qs
        if user.role == "recruiter":
            return base_qs.filter(Q(job__posted_by=user) | Q(job__company__owner=user))
        return base_qs.filter(applicant=user)

    @action(detail=True, methods=["patch"], permission_classes=[IsRecruiter])
    def status(self, request, pk=None):
        application = self.get_object()
        if (
            request.user.role != "admin"
            and application.job.posted_by != request.user
            and application.job.company.owner != request.user
        ):
            raise PermissionDenied("You cannot update applications for jobs outside your company.")

        serializer = ApplicationStatusUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        new_status = data["status"]
        note = data.get("recruiter_notes", "")
        application.record_status_change(new_status, note=note)
        if "recruiter_notes" in data:
            application.recruiter_notes = data["recruiter_notes"]
        if "interview_scheduled_at" in data:
            application.interview_scheduled_at = data["interview_scheduled_at"]
        if "interview_meeting_link" in data:
            application.interview_meeting_link = data["interview_meeting_link"]
        application.save()

        create_notification(
            user=application.applicant,
            title=f"Application Update: {application.job.title}",
            message=f"Your application at {application.job.company.name} is now '{application.get_status_display()}'.",
            notification_type="application_status",
            related_id=str(application.id),
        )
        return Response(JobApplicationSerializer(application, context={"request": request}).data)

    @action(detail=True, methods=["post"], permission_classes=[permissions.IsAuthenticated])
    def withdraw(self, request, pk=None):
        application = self.get_object()
        if application.applicant != request.user:
            raise PermissionDenied("You can only withdraw your own application.")
        if application.status in (JobApplication.Status.SELECTED, JobApplication.Status.REJECTED, JobApplication.Status.WITHDRAWN):
            return Response(
                {"detail": f"Cannot withdraw an application that is already '{application.status}'."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        application.record_status_change(JobApplication.Status.WITHDRAWN, note="Withdrawn by applicant")
        application.save()
        return Response(JobApplicationSerializer(application, context={"request": request}).data)
