from rest_framework import serializers

from apps.jobs.serializers import JobSerializer
from apps.profiles.serializers import UserProfileSerializer

from .models import JobApplication


class JobApplicationCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = JobApplication
        fields = ["resume_file", "resume_id", "cover_letter"]


class JobApplicationSerializer(serializers.ModelSerializer):
    job_detail = JobSerializer(source="job", read_only=True)
    applicant_email = serializers.EmailField(source="applicant.email", read_only=True)
    applicant_name = serializers.CharField(source="applicant.full_name", read_only=True)
    applicant_profile = serializers.SerializerMethodField()

    class Meta:
        model = JobApplication
        fields = [
            "id",
            "job",
            "job_detail",
            "applicant",
            "applicant_email",
            "applicant_name",
            "applicant_profile",
            "resume_file",
            "resume_id",
            "cover_letter",
            "status",
            "recruiter_notes",
            "interview_scheduled_at",
            "interview_meeting_link",
            "status_history",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "job",
            "applicant",
            "status_history",
            "created_at",
            "updated_at",
        ]

    def get_applicant_profile(self, obj):
        request = self.context.get("request")
        if not request or not request.user.is_authenticated:
            return None
        if request.user.role in ("recruiter", "admin") or obj.applicant == request.user:
            profile = getattr(obj.applicant, "profile", None)
            if profile:
                return UserProfileSerializer(profile, context={"request": request}).data
        return None


class ApplicationStatusUpdateSerializer(serializers.Serializer):
    status = serializers.ChoiceField(
        choices=[
            JobApplication.Status.APPLIED,
            JobApplication.Status.UNDER_REVIEW,
            JobApplication.Status.SHORTLISTED,
            JobApplication.Status.INTERVIEW_SCHEDULED,
            JobApplication.Status.REJECTED,
            JobApplication.Status.SELECTED,
        ]
    )
    recruiter_notes = serializers.CharField(required=False, allow_blank=True)
    interview_scheduled_at = serializers.DateTimeField(required=False, allow_null=True)
    interview_meeting_link = serializers.URLField(required=False, allow_blank=True)
