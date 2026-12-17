from rest_framework import serializers

from apps.courses.serializers import CourseListSerializer

from .models import Certificate, Enrollment, QuizAttempt


class EnrollmentSerializer(serializers.ModelSerializer):
    course_detail = CourseListSerializer(source="course", read_only=True)

    class Meta:
        model = Enrollment
        fields = [
            "id",
            "course",
            "course_detail",
            "progress_pct",
            "completed_at",
            "created_at",
            "updated_at",
        ]


class QuizAttemptSerializer(serializers.ModelSerializer):
    quiz_title = serializers.CharField(source="quiz.title", read_only=True)

    class Meta:
        model = QuizAttempt
        fields = [
            "id",
            "quiz",
            "quiz_title",
            "score_pct",
            "correct_count",
            "total_questions",
            "passed",
            "answers",
            "created_at",
        ]


class CertificateSerializer(serializers.ModelSerializer):
    course_title = serializers.CharField(source="course.title", read_only=True)
    instructor_name = serializers.CharField(source="course.instructor_name", read_only=True)
    recipient_name = serializers.SerializerMethodField()

    class Meta:
        model = Certificate
        fields = [
            "id",
            "course",
            "course_title",
            "instructor_name",
            "recipient_name",
            "certificate_code",
            "issued_at",
        ]

    def get_recipient_name(self, obj):
        return obj.user.full_name or obj.user.email
