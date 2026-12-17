from django.db.models import F
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.response import Response

from apps.core.permissions import IsAdminOrReadOnly, IsRecruiter

from .filters import JobFilter
from .models import Company, Job, JobCategory, SavedJob
from .serializers import (
    CompanySerializer,
    JobCategorySerializer,
    JobSerializer,
    SavedJobSerializer,
)


class CompanyViewSet(viewsets.ModelViewSet):
    serializer_class = CompanySerializer
    parser_classes = [JSONParser, MultiPartParser, FormParser]
    search_fields = ["name", "industry", "location"]

    def get_queryset(self):
        user = self.request.user
        qs = Company.objects.all()
        if self.request.query_params.get("mine") == "true" and user.is_authenticated:
            return qs.filter(owner=user)
        return qs

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [permissions.AllowAny()]
        return [IsRecruiter()]

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)

    def perform_update(self, serializer):
        company = self.get_object()
        if self.request.user.role != "admin" and company.owner != self.request.user:
            from rest_framework.exceptions import PermissionDenied

            raise PermissionDenied("You can only modify your own company.")
        serializer.save()


class JobCategoryViewSet(viewsets.ModelViewSet):
    queryset = JobCategory.objects.all()
    serializer_class = JobCategorySerializer
    permission_classes = [IsAdminOrReadOnly]
    pagination_class = None


class JobViewSet(viewsets.ModelViewSet):
    serializer_class = JobSerializer
    filterset_class = JobFilter
    search_fields = ["title", "description", "location", "company__name", "job_skills__name"]
    ordering_fields = ["created_at", "salary_min", "salary_max", "views_count"]

    def get_queryset(self):
        qs = (
            Job.objects.select_related("company", "category", "posted_by")
            .prefetch_related("job_skills", "applications")
            .all()
        )
        user = self.request.user
        if self.request.query_params.get("mine") == "true" and user.is_authenticated:
            if user.role == "admin":
                return qs
            return qs.filter(posted_by=user)
        if user.is_authenticated and user.role == "admin":
            return qs
        if user.is_authenticated and user.role == "recruiter" and self.action in (
            "retrieve",
            "update",
            "partial_update",
            "destroy",
        ):
            from django.db.models import Q

            return qs.filter(Q(is_published=True) | Q(posted_by=user))
        return qs.filter(is_published=True)

    def get_permissions(self):
        if self.action in ("list", "retrieve", "featured"):
            return [permissions.AllowAny()]
        if self.action in ("apply", "save", "recommended", "saved"):
            return [permissions.IsAuthenticated()]
        return [IsRecruiter()]

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        Job.objects.filter(pk=instance.pk).update(views_count=F("views_count") + 1)
        instance.refresh_from_db()
        serializer = self.get_serializer(instance)
        return Response(serializer.data)

    def perform_create(self, serializer):
        serializer.save(posted_by=self.request.user)

    def perform_update(self, serializer):
        job = self.get_object()
        if self.request.user.role != "admin" and job.posted_by != self.request.user:
            from rest_framework.exceptions import PermissionDenied

            raise PermissionDenied("You can only edit jobs you posted.")
        serializer.save()

    def perform_destroy(self, instance):
        if self.request.user.role != "admin" and instance.posted_by != self.request.user:
            from rest_framework.exceptions import PermissionDenied

            raise PermissionDenied("You can only delete jobs you posted.")
        instance.delete()

    @action(detail=False, methods=["get"], permission_classes=[permissions.AllowAny])
    def featured(self, request):
        jobs = self.get_queryset().filter(is_featured=True)[:10]
        serializer = self.get_serializer(jobs, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=["get"], permission_classes=[permissions.IsAuthenticated])
    def recommended(self, request):
        from apps.ai_services.career_recommender import recommend_jobs_for_user

        jobs = recommend_jobs_for_user(request.user, limit=15)
        serializer = self.get_serializer(jobs, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=["get"], permission_classes=[permissions.IsAuthenticated])
    def saved(self, request):
        saved_qs = SavedJob.objects.filter(user=request.user).select_related("job", "job__company")
        page = self.paginate_queryset(saved_qs)
        if page is not None:
            serializer = SavedJobSerializer(page, many=True, context={"request": request})
            return self.get_paginated_response(serializer.data)
        serializer = SavedJobSerializer(saved_qs, many=True, context={"request": request})
        return Response(serializer.data)

    @action(detail=True, methods=["post"], permission_classes=[permissions.IsAuthenticated])
    def save(self, request, pk=None):
        job = self.get_object()
        saved_obj = SavedJob.objects.filter(user=request.user, job=job).first()
        if saved_obj:
            saved_obj.delete()
            return Response({"saved": False, "detail": "Job removed from saved list."})
        SavedJob.objects.create(user=request.user, job=job)
        return Response({"saved": True, "detail": "Job saved successfully."}, status=status.HTTP_201_CREATED)

    @action(
        detail=True,
        methods=["post"],
        permission_classes=[permissions.IsAuthenticated],
        parser_classes=[JSONParser, MultiPartParser, FormParser],
    )
    def apply(self, request, pk=None):
        from apps.applications.models import JobApplication
        from apps.applications.serializers import JobApplicationCreateSerializer, JobApplicationSerializer

        job = self.get_object()
        if not job.is_published:
            return Response(
                {"detail": "This job is no longer accepting applications."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if JobApplication.objects.filter(job=job, applicant=request.user).exists():
            return Response(
                {"detail": "You have already applied to this job."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        serializer = JobApplicationCreateSerializer(
            data=request.data,
            context={"request": request, "job": job},
        )
        serializer.is_valid(raise_exception=True)
        application = serializer.save(job=job, applicant=request.user)
        return Response(
            JobApplicationSerializer(application, context={"request": request}).data,
            status=status.HTTP_201_CREATED,
        )
