from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.core.permissions import IsAdminOrReadOnly

from .models import (
    CodingBookmark,
    CodingQuestion,
    CodingSubmission,
    CodingTopic,
    UserCodingProgress,
)
from .sandbox import execute_in_sandbox, is_sandbox_configured
from .serializers import (
    CodingQuestionSerializer,
    CodingSubmissionSerializer,
    CodingTopicSerializer,
    UserCodingProgressSerializer,
)


class CodingTopicViewSet(viewsets.ModelViewSet):
    queryset = CodingTopic.objects.all()
    serializer_class = CodingTopicSerializer
    permission_classes = [IsAdminOrReadOnly]
    pagination_class = None


class CodingQuestionViewSet(viewsets.ModelViewSet):
    serializer_class = CodingQuestionSerializer
    permission_classes = [IsAdminOrReadOnly]
    filterset_fields = ["question_type", "language_category", "difficulty", "topic"]
    search_fields = ["title", "description", "language_category", "topic__name"]

    def get_queryset(self):
        qs = CodingQuestion.objects.select_related("topic").prefetch_related("test_cases")
        if self.request.user.is_authenticated and self.request.user.role == "admin":
            return qs
        return qs.filter(is_published=True)

    @action(detail=True, methods=["post"], permission_classes=[permissions.IsAuthenticated])
    def bookmark(self, request, pk=None):
        question = self.get_object()
        existing = CodingBookmark.objects.filter(user=request.user, question=question).first()
        if existing:
            existing.delete()
            return Response({"bookmarked": False})
        CodingBookmark.objects.create(user=request.user, question=question)
        return Response({"bookmarked": True}, status=status.HTTP_201_CREATED)


class CodingSubmissionViewSet(viewsets.ModelViewSet):
    serializer_class = CodingSubmissionSerializer
    permission_classes = [permissions.IsAuthenticated]
    http_method_names = ["get", "post"]

    def get_queryset(self):
        return CodingSubmission.objects.filter(user=self.request.user).select_related("question")

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        question = serializer.validated_data["question"]

        already_solved = CodingSubmission.objects.filter(
            user=request.user,
            question=question,
            status=CodingSubmission.Status.ACCEPTED,
        ).exists()

        if question.question_type == CodingQuestion.QuestionType.MCQ:
            chosen = serializer.validated_data.get("selected_option")
            if chosen is None:
                return Response(
                    {"detail": "selected_option is required for MCQ questions."},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            is_correct = chosen == question.mcq_correct_index
            submission = CodingSubmission.objects.create(
                user=request.user,
                question=question,
                language=question.language_category.lower(),
                selected_option=chosen,
                status=CodingSubmission.Status.ACCEPTED if is_correct else CodingSubmission.Status.WRONG_ANSWER,
                passed_test_cases=1 if is_correct else 0,
                total_test_cases=1,
                execution_output=question.explanation if is_correct else "Incorrect option selected.",
            )
            if is_correct and not already_solved:
                self._increment_progress(request.user, question)
            return Response(CodingSubmissionSerializer(submission).data, status=status.HTTP_201_CREATED)

        # Coding challenge -> delegate exclusively to external sandbox provider
        source_code = (serializer.validated_data.get("source_code") or "").strip()
        if not source_code:
            return Response(
                {"detail": "source_code is required for coding challenges."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        test_cases = list(question.test_cases.all())
        result = execute_in_sandbox(
            language=serializer.validated_data.get("language", question.language_category),
            source_code=source_code,
            test_cases=test_cases,
        )
        submission = CodingSubmission.objects.create(
            user=request.user,
            question=question,
            language=serializer.validated_data.get("language", question.language_category),
            source_code=source_code,
            status=result.status,
            passed_test_cases=result.passed_cases,
            total_test_cases=result.total_cases,
            runtime_ms=result.runtime_ms,
            execution_output=result.output,
        )
        if result.passed and not already_solved:
            self._increment_progress(request.user, question)

        payload = CodingSubmissionSerializer(submission).data
        payload["sandbox_configured"] = is_sandbox_configured()
        return Response(payload, status=status.HTTP_201_CREATED)

    def _increment_progress(self, user, question):
        progress, _ = UserCodingProgress.objects.get_or_create(user=user)
        progress.total_solved += 1
        progress.total_points += question.points
        if question.difficulty == CodingQuestion.Difficulty.EASY:
            progress.easy_solved += 1
        elif question.difficulty == CodingQuestion.Difficulty.MEDIUM:
            progress.medium_solved += 1
        elif question.difficulty == CodingQuestion.Difficulty.HARD:
            progress.hard_solved += 1
        progress.current_streak_days = max(1, progress.current_streak_days)
        progress.save()


class CodingProgressView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        progress, _ = UserCodingProgress.objects.get_or_create(user=request.user)
        leaderboard = UserCodingProgress.objects.select_related("user").order_by("-total_points", "-total_solved")[:10]
        return Response(
            {
                "progress": UserCodingProgressSerializer(progress).data,
                "leaderboard": UserCodingProgressSerializer(leaderboard, many=True).data,
                "sandbox_configured": is_sandbox_configured(),
            }
        )
