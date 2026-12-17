from django.db.models import Q
from django.utils import timezone
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.ai_services.interview_engine import (
    evaluate_interview_answer,
    generate_final_interview_report,
)
from apps.ai_services.providers.base import (
    AIConfigurationError,
    AIProviderError,
    AIQuotaExceededError,
)
from apps.ai_services.providers.openai_compat import is_ai_configured
from apps.ai_services.question_generator import generate_interview_questions_with_ai
from apps.core.permissions import IsAdminUserRole

from .models import (
    InterviewAnswer,
    InterviewBankQuestion,
    InterviewFeedback,
    InterviewQuestion,
    InterviewReport,
    InterviewSession,
)
from .serializers import (
    InterviewBankQuestionSerializer,
    InterviewFeedbackSerializer,
    InterviewReportSerializer,
    InterviewSessionSerializer,
    StartInterviewSerializer,
    SubmitInterviewAnswerSerializer,
)


class InterviewBankViewSet(viewsets.ModelViewSet):
    """Admin-managed curated interview question bank."""

    queryset = InterviewBankQuestion.objects.all()
    serializer_class = InterviewBankQuestionSerializer
    filterset_fields = ["category", "difficulty", "is_active"]
    search_fields = ["category", "question_text"]

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [permissions.IsAuthenticated()]
        return [IsAdminUserRole()]


class InterviewSessionViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = InterviewSessionSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        qs = InterviewSession.objects.prefetch_related("questions__answer__feedback").select_related("report")
        if self.request.user.role == "admin":
            return qs
        return qs.filter(user=self.request.user)

    @action(detail=False, methods=["post"])
    def start(self, request):
        serializer = StartInterviewSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        count = data["question_count"]

        generated = []
        source = "curated_bank"
        if is_ai_configured():
            try:
                generated = generate_interview_questions_with_ai(
                    user=request.user,
                    job_role=data["job_role"],
                    experience_level=data["experience_level"],
                    interview_type=data["interview_type"],
                    difficulty=data["difficulty"],
                    count=count,
                )
                if generated:
                    source = "ai_generated"
            except (AIConfigurationError, AIProviderError, AIQuotaExceededError):
                generated = []

        if not generated:
            bank_qs = InterviewBankQuestion.objects.filter(
                is_active=True
            ).filter(
                Q(category__icontains=data["interview_type"]) | Q(category__icontains=data["job_role"])
            )
            if not bank_qs.exists():
                bank_qs = InterviewBankQuestion.objects.filter(is_active=True)
            bank_items = list(bank_qs.order_by("?")[:count])
            if not bank_items:
                return Response(
                    {
                        "detail": (
                            "No interview questions available. Configure AI_API_KEY or seed the interview question bank."
                        )
                    },
                    status=status.HTTP_503_SERVICE_UNAVAILABLE,
                )
            generated = [
                {
                    "category": item.category,
                    "question_text": item.question_text,
                    "expected_topics": item.expected_topics,
                }
                for item in bank_items
            ]

        session = InterviewSession.objects.create(
            user=request.user,
            job_role=data["job_role"],
            experience_level=data["experience_level"],
            interview_type=data["interview_type"],
            difficulty=data["difficulty"],
            duration_minutes=data["duration_minutes"],
            total_questions=len(generated),
            source=source,
        )
        for idx, q in enumerate(generated, start=1):
            InterviewQuestion.objects.create(
                session=session,
                order=idx,
                category=q.get("category", data["interview_type"]),
                question_text=q["question_text"],
                expected_topics=q.get("expected_topics", []),
            )

        return Response(InterviewSessionSerializer(session).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["post"])
    def answer(self, request, pk=None):
        session = self.get_object()
        if session.user != request.user and request.user.role != "admin":
            return Response({"detail": "Forbidden."}, status=status.HTTP_403_FORBIDDEN)

        serializer = SubmitInterviewAnswerSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        question = session.questions.filter(pk=data["question_id"]).first()
        if not question:
            return Response({"detail": "Question not found in this session."}, status=status.HTTP_404_NOT_FOUND)

        answer_obj, _ = InterviewAnswer.objects.update_or_create(
            question=question,
            defaults={
                "answer_text": data["answer_text"],
                "audio_transcript": data.get("audio_transcript", ""),
                "duration_seconds": data.get("duration_seconds", 0),
            },
        )

        # Evaluate via configured AI provider; if unconfigured, store response honestly without fake scores
        if is_ai_configured():
            try:
                eval_data = evaluate_interview_answer(
                    user=request.user,
                    job_role=session.job_role,
                    experience_level=session.experience_level,
                    question_text=question.question_text,
                    answer_text=answer_obj.answer_text,
                )
                feedback, _ = InterviewFeedback.objects.update_or_create(
                    answer=answer_obj,
                    defaults={"ai_configured": True, **eval_data},
                )
            except (AIConfigurationError, AIProviderError, AIQuotaExceededError) as exc:
                feedback, _ = InterviewFeedback.objects.update_or_create(
                    answer=answer_obj,
                    defaults={
                        "ai_configured": False,
                        "feedback_summary": f"Answer saved. AI evaluation unavailable: {exc}",
                    },
                )
        else:
            feedback, _ = InterviewFeedback.objects.update_or_create(
                answer=answer_obj,
                defaults={
                    "ai_configured": False,
                    "feedback_summary": (
                        "Answer recorded. Configure AI_API_KEY on the backend to enable automated AI scoring and feedback."
                    ),
                },
            )

        if session.current_question_index < question.order:
            session.current_question_index = question.order
            session.save(update_fields=["current_question_index"])

        return Response(
            {
                "question_id": str(question.id),
                "answer_id": str(answer_obj.id),
                "feedback": InterviewFeedbackSerializer(feedback).data,
            }
        )

    @action(detail=True, methods=["post"])
    def finish(self, request, pk=None):
        session = self.get_object()
        if session.user != request.user and request.user.role != "admin":
            return Response({"detail": "Forbidden."}, status=status.HTTP_403_FORBIDDEN)

        session.status = InterviewSession.Status.COMPLETED
        session.completed_at = timezone.now()
        session.save(update_fields=["status", "completed_at"])

        qa_summary = []
        for q in session.questions.all():
            ans = getattr(q, "answer", None)
            qa_summary.append(
                {
                    "question": q.question_text,
                    "answer": ans.answer_text if ans else "",
                }
            )

        if is_ai_configured():
            try:
                report_data = generate_final_interview_report(request.user, session, qa_summary)
                report, _ = InterviewReport.objects.update_or_create(
                    session=session,
                    defaults={"ai_configured": True, **report_data, "summary_message": "AI report generated."},
                )
            except (AIConfigurationError, AIProviderError, AIQuotaExceededError) as exc:
                report, _ = InterviewReport.objects.update_or_create(
                    session=session,
                    defaults={
                        "ai_configured": False,
                        "summary_message": f"Session completed. AI report unavailable: {exc}",
                    },
                )
        else:
            report, _ = InterviewReport.objects.update_or_create(
                session=session,
                defaults={
                    "ai_configured": False,
                    "summary_message": (
                        "Session completed and answers saved. Configure AI_API_KEY on the backend for full AI evaluation reports."
                    ),
                },
            )

        return Response(InterviewReportSerializer(report).data)

    @action(detail=True, methods=["get"])
    def report(self, request, pk=None):
        session = self.get_object()
        report = getattr(session, "report", None)
        if not report:
            return Response(
                {"detail": "Interview report not yet generated. Call /finish/ first."},
                status=status.HTTP_404_NOT_FOUND,
            )
        return Response(InterviewReportSerializer(report).data)
