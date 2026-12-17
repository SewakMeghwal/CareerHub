from django.db.models import Count, Q
from django.db.models.functions import TruncDate
from django.utils import timezone
from datetime import timedelta
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.applications.models import JobApplication
from apps.core.permissions import IsRecruiter
from apps.jobs.models import Company, Job


class RecruiterDashboardView(APIView):
    """Recruiter hiring KPIs, pipeline counts, and recent application trends."""

    permission_classes = [IsRecruiter]

    def get(self, request):
        user = request.user
        if user.role == "admin":
            jobs_qs = Job.objects.all()
            companies_qs = Company.objects.all()
            apps_qs = JobApplication.objects.all()
        else:
            jobs_qs = Job.objects.filter(Q(posted_by=user) | Q(company__owner=user)).distinct()
            companies_qs = Company.objects.filter(owner=user)
            apps_qs = JobApplication.objects.filter(
                Q(job__posted_by=user) | Q(job__company__owner=user)
            ).distinct()

        status_counts = dict(
            apps_qs.values("status").annotate(count=Count("id")).values_list("status", "count")
        )

        since = timezone.now() - timedelta(days=14)
        daily_trend = list(
            apps_qs.filter(created_at__gte=since)
            .annotate(date=TruncDate("created_at"))
            .values("date")
            .annotate(applications=Count("id"))
            .order_by("date")
        )
        for row in daily_trend:
            row["date"] = row["date"].isoformat()

        top_jobs = list(
            jobs_qs.annotate(app_count=Count("applications"))
            .order_by("-app_count")
            .values("id", "title", "app_count", "views_count", "is_published")[:5]
        )

        return Response(
            {
                "total_companies": companies_qs.count(),
                "total_jobs": jobs_qs.count(),
                "active_jobs": jobs_qs.filter(is_published=True).count(),
                "total_applications": apps_qs.count(),
                "shortlisted_candidates": status_counts.get("shortlisted", 0),
                "interviews_scheduled": status_counts.get("interview_scheduled", 0),
                "selected_candidates": status_counts.get("selected", 0),
                "pipeline_breakdown": status_counts,
                "daily_applications": daily_trend,
                "top_jobs": top_jobs,
            }
        )
