from django.http import HttpResponse
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.ai_services.providers.base import (
    AIConfigurationError,
    AIProviderError,
    AIQuotaExceededError,
)
from apps.ai_services.resume_analyzer import (
    analyze_resume_with_ai,
    rewrite_resume_section_with_ai,
)
from apps.core.permissions import IsAdminOrReadOnly

from .models import Resume, ResumeAnalysis, ResumeTemplate
from .pdf import render_resume_pdf
from .serializers import (
    ResumeAnalysisSerializer,
    ResumeSerializer,
    ResumeTemplateSerializer,
)


class ResumeTemplateViewSet(viewsets.ModelViewSet):
    queryset = ResumeTemplate.objects.filter(is_active=True)
    serializer_class = ResumeTemplateSerializer
    permission_classes = [IsAdminOrReadOnly]
    pagination_class = None


class ResumeViewSet(viewsets.ModelViewSet):
    serializer_class = ResumeSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return (
            Resume.objects.filter(user=self.request.user)
            .select_related("template")
            .prefetch_related("experiences", "educations", "projects", "skills", "analyses")
        )

    def perform_create(self, serializer):
        is_primary = serializer.validated_data.get("is_primary", False)
        if is_primary:
            Resume.objects.filter(user=self.request.user).update(is_primary=False)
        serializer.save(user=self.request.user)

    def perform_update(self, serializer):
        if serializer.validated_data.get("is_primary"):
            Resume.objects.filter(user=self.request.user).exclude(pk=self.get_object().pk).update(
                is_primary=False
            )
        serializer.save()

    @action(detail=True, methods=["post"])
    def analyze(self, request, pk=None):
        resume = self.get_object()
        jd = request.data.get("job_description", "")
        resume_payload = ResumeSerializer(resume).data
        try:
            result = analyze_resume_with_ai(request.user, resume_payload=resume_payload, job_description=jd)
        except AIConfigurationError as exc:
            return Response(
                {"ai_configured": False, "detail": str(exc)},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )
        except AIQuotaExceededError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_429_TOO_MANY_REQUESTS)
        except AIProviderError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_502_BAD_GATEWAY)

        analysis = ResumeAnalysis.objects.create(
            resume=resume,
            target_job_description=jd,
            ats_score=result["ats_score"],
            missing_keywords=result["missing_keywords"],
            suggestions=result["suggestions"],
            improved_summary=result["improved_summary"],
            raw_feedback=result.get("section_feedback", {}),
        )
        return Response(
            {"ai_configured": True, "analysis": ResumeAnalysisSerializer(analysis).data}
        )

    @action(detail=True, methods=["post"])
    def rewrite(self, request, pk=None):
        resume = self.get_object()
        section_type = request.data.get("section_type", "summary")
        content = request.data.get("content") or resume.summary or ""
        target_role = request.data.get("target_role") or resume.headline or resume.title
        try:
            result = rewrite_resume_section_with_ai(
                user=request.user,
                section_type=section_type,
                content=content,
                target_role=target_role,
            )
            return Response({"ai_configured": True, **result})
        except AIConfigurationError as exc:
            return Response(
                {"ai_configured": False, "detail": str(exc)},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )
        except AIQuotaExceededError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_429_TOO_MANY_REQUESTS)
        except AIProviderError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_502_BAD_GATEWAY)

    @action(detail=True, methods=["get"])
    def download(self, request, pk=None):
        resume = self.get_object()
        pdf_bytes = render_resume_pdf(resume)
        filename = f"{resume.title.lower().replace(' ', '_')}.pdf"
        response = HttpResponse(pdf_bytes, content_type="application/pdf")
        response["Content-Disposition"] = f'attachment; filename="{filename}"'
        return response
