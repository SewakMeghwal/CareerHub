from django.http import HttpResponse
from django.utils import timezone
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.courses.models import Course, CourseCategory, Lesson, Question, Quiz
from apps.courses.serializers import (
    AdminQuestionSerializer,
    CourseCategorySerializer,
    CourseDetailSerializer,
    CourseListSerializer,
    LessonSerializer,
    QuizSerializer,
)
from apps.core.permissions import IsAdminOrReadOnly, IsAdminUserRole
from apps.learning.models import (
    Certificate,
    CourseBookmark,
    Enrollment,
    LessonProgress,
    QuizAttempt,
)
from apps.learning.pdf import render_certificate_pdf
from apps.learning.serializers import (
    CertificateSerializer,
    EnrollmentSerializer,
    QuizAttemptSerializer,
)
from apps.notifications.services import create_notification


class CourseCategoryViewSet(viewsets.ModelViewSet):
    queryset = CourseCategory.objects.all()
    serializer_class = CourseCategorySerializer
    permission_classes = [IsAdminOrReadOnly]
    pagination_class = None


class CourseViewSet(viewsets.ModelViewSet):
    filterset_fields = ["category", "difficulty", "is_featured"]
    search_fields = ["title", "description", "instructor_name", "category__name"]
    ordering_fields = ["created_at", "duration_minutes", "title"]

    def get_queryset(self):
        qs = Course.objects.select_related("category").prefetch_related("lessons", "quizzes__questions")
        if self.request.user.is_authenticated and self.request.user.role == "admin":
            return qs
        return qs.filter(is_published=True)

    def get_serializer_class(self):
        if self.action == "retrieve":
            return CourseDetailSerializer
        return CourseListSerializer

    def get_permissions(self):
        if self.action in ("list", "retrieve", "featured", "recommended"):
            return [permissions.AllowAny()]
        if self.action in ("enroll", "bookmark", "my_learning", "bookmarks"):
            return [permissions.IsAuthenticated()]
        return [IsAdminUserRole()]

    @action(detail=False, methods=["get"], permission_classes=[permissions.AllowAny])
    def featured(self, request):
        courses = self.get_queryset().filter(is_featured=True)[:10]
        return Response(CourseListSerializer(courses, many=True, context={"request": request}).data)

    @action(detail=False, methods=["get"], permission_classes=[permissions.IsAuthenticated])
    def recommended(self, request):
        from apps.ai_services.career_recommender import recommend_courses_for_user

        courses = recommend_courses_for_user(request.user, limit=10)
        return Response(CourseListSerializer(courses, many=True, context={"request": request}).data)

    @action(detail=False, methods=["get"], url_path="my-learning", permission_classes=[permissions.IsAuthenticated])
    def my_learning(self, request):
        enrollments = Enrollment.objects.filter(user=request.user).select_related("course", "course__category")
        return Response(EnrollmentSerializer(enrollments, many=True, context={"request": request}).data)

    @action(detail=False, methods=["get"], permission_classes=[permissions.IsAuthenticated])
    def bookmarks(self, request):
        courses = Course.objects.filter(bookmarks__user=request.user, is_published=True).select_related("category")
        return Response(CourseListSerializer(courses, many=True, context={"request": request}).data)

    @action(detail=True, methods=["post"], permission_classes=[permissions.IsAuthenticated])
    def enroll(self, request, pk=None):
        course = self.get_object()
        enrollment, created = Enrollment.objects.get_or_create(user=request.user, course=course)
        if created:
            create_notification(
                user=request.user,
                title="Enrolled in Course",
                message=f"You have successfully enrolled in '{course.title}'.",
                notification_type="course_update",
                related_id=str(course.id),
            )
        return Response(
            EnrollmentSerializer(enrollment, context={"request": request}).data,
            status=status.HTTP_201_CREATED if created else status.HTTP_200_OK,
        )

    @action(detail=True, methods=["post"], permission_classes=[permissions.IsAuthenticated])
    def bookmark(self, request, pk=None):
        course = self.get_object()
        existing = CourseBookmark.objects.filter(user=request.user, course=course).first()
        if existing:
            existing.delete()
            return Response({"bookmarked": False})
        CourseBookmark.objects.create(user=request.user, course=course)
        return Response({"bookmarked": True}, status=status.HTTP_201_CREATED)


class LessonViewSet(viewsets.ModelViewSet):
    queryset = Lesson.objects.select_related("course").all()
    serializer_class = LessonSerializer

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [permissions.AllowAny()]
        if self.action == "complete":
            return [permissions.IsAuthenticated()]
        return [IsAdminUserRole()]

    @action(detail=True, methods=["post"], permission_classes=[permissions.IsAuthenticated])
    def complete(self, request, pk=None):
        lesson = self.get_object()
        enrollment, _ = Enrollment.objects.get_or_create(user=request.user, course=lesson.course)
        lp, _ = LessonProgress.objects.get_or_create(enrollment=enrollment, lesson=lesson)
        lp.is_completed = True
        lp.completed_at = timezone.now()
        if "watched_seconds" in request.data:
            try:
                lp.watched_seconds = int(request.data["watched_seconds"])
            except (TypeError, ValueError):
                pass
        lp.save()

        progress_pct = enrollment.recalculate_progress()
        certificate = None
        if progress_pct >= 100:
            certificate, cert_created = Certificate.objects.get_or_create(
                user=request.user,
                course=lesson.course,
            )
            if cert_created:
                create_notification(
                    user=request.user,
                    title="Certificate Earned!",
                    message=f"Congratulations! Your certificate for '{lesson.course.title}' is ready to download.",
                    notification_type="certificate_ready",
                    related_id=str(certificate.id),
                )

        return Response(
            {
                "lesson_id": str(lesson.id),
                "is_completed": True,
                "progress_pct": progress_pct,
                "certificate_id": str(certificate.id) if certificate else None,
            }
        )


class QuizViewSet(viewsets.ModelViewSet):
    queryset = Quiz.objects.prefetch_related("questions").all()
    serializer_class = QuizSerializer

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [permissions.IsAuthenticated()]
        if self.action == "submit":
            return [permissions.IsAuthenticated()]
        return [IsAdminUserRole()]

    @action(detail=True, methods=["post"], permission_classes=[permissions.IsAuthenticated])
    def submit(self, request, pk=None):
        quiz = self.get_object()
        answers = request.data.get("answers", {})
        if not isinstance(answers, dict):
            return Response({"detail": "answers must be a mapping of question_id to option index."}, status=400)

        questions = list(quiz.questions.all())
        total = len(questions)
        correct = 0
        details = []
        for q in questions:
            chosen = answers.get(str(q.id))
            is_correct = chosen == q.correct_option_index
            if is_correct:
                correct += 1
            details.append(
                {
                    "question_id": str(q.id),
                    "chosen_index": chosen,
                    "correct_option_index": q.correct_option_index,
                    "is_correct": is_correct,
                    "explanation": q.explanation,
                }
            )

        score_pct = int(round((correct / total) * 100)) if total else 0
        passed = score_pct >= quiz.passing_score_pct
        attempt = QuizAttempt.objects.create(
            user=request.user,
            quiz=quiz,
            score_pct=score_pct,
            correct_count=correct,
            total_questions=total,
            passed=passed,
            answers=answers,
        )
        return Response(
            {
                "attempt": QuizAttemptSerializer(attempt).data,
                "results": details,
            }
        )


class QuestionAdminViewSet(viewsets.ModelViewSet):
    queryset = Question.objects.all()
    serializer_class = AdminQuestionSerializer
    permission_classes = [IsAdminUserRole]


class CertificateListView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        certs = Certificate.objects.filter(user=request.user).select_related("course")
        return Response(CertificateSerializer(certs, many=True).data)


class CertificateDownloadView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, pk):
        cert = Certificate.objects.filter(pk=pk, user=request.user).select_related("course", "user").first()
        if not cert:
            return Response({"detail": "Certificate not found."}, status=status.HTTP_404_NOT_FOUND)
        pdf_bytes = render_certificate_pdf(cert)
        response = HttpResponse(pdf_bytes, content_type="application/pdf")
        response["Content-Disposition"] = f'attachment; filename="certificate-{cert.certificate_code}.pdf"'
        return response
