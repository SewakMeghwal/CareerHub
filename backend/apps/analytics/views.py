from django.db.models import Avg, Count
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.models import CustomUser
from apps.accounts.serializers import UserSerializer
from apps.ai_services.career_recommender import (
    recommend_courses_for_user,
    recommend_jobs_for_user,
)
from apps.applications.models import JobApplication
from apps.applications.serializers import JobApplicationSerializer
from apps.coding.models import CodingQuestion, UserCodingProgress
from apps.core.permissions import IsAdminUserRole
from apps.courses.models import Course
from apps.courses.serializers import CourseListSerializer
from apps.interviews.models import InterviewReport, InterviewSession
from apps.jobs.models import Company, Job, SavedJob
from apps.jobs.serializers import JobSerializer
from apps.learning.models import Certificate, Enrollment
from apps.learning.serializers import EnrollmentSerializer

from .models import UserActivity


class CareerDashboardView(APIView):
    """Personalized CareerHub dashboard for Job Seekers (and general authenticated users)."""

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        user = request.user
        profile = getattr(user, "profile", None)
        profile_completion = profile.profile_completion_pct if profile else 0

        recent_apps = JobApplication.objects.filter(applicant=user).select_related("job", "job__company")[:5]
        saved_count = SavedJob.objects.filter(user=user).count()
        enrollments = Enrollment.objects.filter(user=user).select_related("course", "course__category")[:5]
        certs_count = Certificate.objects.filter(user=user).count()

        interviews_qs = InterviewSession.objects.filter(user=user)
        avg_interview_score = (
            InterviewReport.objects.filter(session__user=user, overall_score__isnull=False)
            .aggregate(avg=Avg("overall_score"))
            .get("avg")
        )

        coding_progress, _ = UserCodingProgress.objects.get_or_create(user=user)

        rec_jobs = recommend_jobs_for_user(user, limit=5)
        rec_courses = recommend_courses_for_user(user, limit=4)

        activities = list(
            UserActivity.objects.filter(user=user).values("id", "activity_type", "description", "created_at")[:10]
        )

        return Response(
            {
                "welcome_name": user.full_name or user.email.split("@")[0],
                "profile_completion_pct": profile_completion,
                "stats": {
                    "applications_count": JobApplication.objects.filter(applicant=user).count(),
                    "saved_jobs_count": saved_count,
                    "enrolled_courses_count": Enrollment.objects.filter(user=user).count(),
                    "certificates_count": certs_count,
                    "interviews_completed": interviews_qs.filter(status="completed").count(),
                    "average_interview_score": round(avg_interview_score, 1) if avg_interview_score else None,
                    "coding_solved": coding_progress.total_solved,
                    "coding_points": coding_progress.total_points,
                },
                "recommended_jobs": JobSerializer(rec_jobs, many=True, context={"request": request}).data,
                "recommended_courses": CourseListSerializer(rec_courses, many=True, context={"request": request}).data,
                "recent_applications": JobApplicationSerializer(
                    recent_apps, many=True, context={"request": request}
                ).data,
                "courses_in_progress": EnrollmentSerializer(
                    enrollments, many=True, context={"request": request}
                ).data,
                "recent_activities": activities,
            }
        )


class AdminPlatformAnalyticsView(APIView):
    """Platform-wide analytics strictly restricted to Administrators."""

    permission_classes = [IsAdminUserRole]

    def get(self, request):
        role_counts = dict(
            CustomUser.objects.values("role").annotate(count=Count("id")).values_list("role", "count")
        )
        app_status_counts = dict(
            JobApplication.objects.values("status").annotate(count=Count("id")).values_list("status", "count")
        )

        return Response(
            {
                "totals": {
                    "users": CustomUser.objects.count(),
                    "job_seekers": role_counts.get("job_seeker", 0),
                    "recruiters": role_counts.get("recruiter", 0),
                    "admins": role_counts.get("admin", 0),
                    "companies": Company.objects.count(),
                    "jobs": Job.objects.count(),
                    "published_jobs": Job.objects.filter(is_published=True).count(),
                    "applications": JobApplication.objects.count(),
                    "courses": Course.objects.count(),
                    "interviews": InterviewSession.objects.count(),
                    "coding_questions": CodingQuestion.objects.count(),
                },
                "role_distribution": role_counts,
                "application_status_distribution": app_status_counts,
            }
        )


class AdminUserManagementViewSet(viewsets.ModelViewSet):
    """Admin-only user management (search, filter, activate/deactivate, role)."""

    queryset = CustomUser.objects.all().order_by("-created_at")
    serializer_class = UserSerializer
    permission_classes = [IsAdminUserRole]
    filterset_fields = ["role", "is_active", "is_email_verified"]
    search_fields = ["email", "full_name"]
    http_method_names = ["get", "patch", "delete"]

    @action(detail=True, methods=["post"])
    def toggle_active(self, request, pk=None):
        user = self.get_object()
        if user == request.user:
            return Response(
                {"detail": "You cannot deactivate your own administrator account."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        user.is_active = not user.is_active
        user.save(update_fields=["is_active"])
        return Response(UserSerializer(user).data)
