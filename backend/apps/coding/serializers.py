from rest_framework import serializers

from .models import (
    CodingBookmark,
    CodingQuestion,
    CodingSubmission,
    CodingTestCase,
    CodingTopic,
    UserCodingProgress,
)


class CodingTopicSerializer(serializers.ModelSerializer):
    class Meta:
        model = CodingTopic
        fields = ["id", "name", "slug", "description"]
        read_only_fields = ["id", "slug"]


class CodingTestCaseSerializer(serializers.ModelSerializer):
    class Meta:
        model = CodingTestCase
        fields = ["id", "input_data", "expected_output", "is_sample", "order"]


class CodingQuestionSerializer(serializers.ModelSerializer):
    topic_detail = CodingTopicSerializer(source="topic", read_only=True)
    sample_test_cases = serializers.SerializerMethodField()
    is_bookmarked = serializers.SerializerMethodField()
    is_solved = serializers.SerializerMethodField()

    class Meta:
        model = CodingQuestion
        fields = [
            "id",
            "topic",
            "topic_detail",
            "title",
            "slug",
            "question_type",
            "language_category",
            "difficulty",
            "description",
            "input_format",
            "output_format",
            "constraints",
            "example_input",
            "example_output",
            "starter_code",
            "mcq_options",
            "mcq_correct_index",
            "explanation",
            "points",
            "is_published",
            "sample_test_cases",
            "is_bookmarked",
            "is_solved",
            "created_at",
        ]
        read_only_fields = ["id", "slug", "created_at"]

    def get_sample_test_cases(self, obj):
        samples = obj.test_cases.filter(is_sample=True)
        return CodingTestCaseSerializer(samples, many=True).data

    def get_is_bookmarked(self, obj):
        request = self.context.get("request")
        if not request or not request.user.is_authenticated:
            return False
        return CodingBookmark.objects.filter(user=request.user, question=obj).exists()

    def get_is_solved(self, obj):
        request = self.context.get("request")
        if not request or not request.user.is_authenticated:
            return False
        return CodingSubmission.objects.filter(
            user=request.user,
            question=obj,
            status=CodingSubmission.Status.ACCEPTED,
        ).exists()

    def to_representation(self, instance):
        data = super().to_representation(instance)
        request = self.context.get("request")
        if not (request and request.user.is_authenticated and request.user.role == "admin"):
            data.pop("mcq_correct_index", None)
        return data


class CodingSubmissionSerializer(serializers.ModelSerializer):
    question_title = serializers.CharField(source="question.title", read_only=True)

    class Meta:
        model = CodingSubmission
        fields = [
            "id",
            "question",
            "question_title",
            "language",
            "source_code",
            "selected_option",
            "status",
            "passed_test_cases",
            "total_test_cases",
            "runtime_ms",
            "execution_output",
            "created_at",
        ]
        read_only_fields = [
            "id",
            "status",
            "passed_test_cases",
            "total_test_cases",
            "runtime_ms",
            "execution_output",
            "created_at",
        ]


class UserCodingProgressSerializer(serializers.ModelSerializer):
    user_name = serializers.SerializerMethodField()

    class Meta:
        model = UserCodingProgress
        fields = [
            "user_name",
            "total_solved",
            "easy_solved",
            "medium_solved",
            "hard_solved",
            "total_points",
            "current_streak_days",
        ]

    def get_user_name(self, obj):
        return obj.user.full_name or obj.user.email.split("@")[0]
