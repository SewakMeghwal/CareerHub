from rest_framework import serializers

from .models import (
    InterviewAnswer,
    InterviewBankQuestion,
    InterviewFeedback,
    InterviewQuestion,
    InterviewReport,
    InterviewSession,
)


class InterviewBankQuestionSerializer(serializers.ModelSerializer):
    class Meta:
        model = InterviewBankQuestion
        fields = [
            "id",
            "category",
            "difficulty",
            "question_text",
            "expected_topics",
            "sample_answer_guide",
            "is_active",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]


class InterviewFeedbackSerializer(serializers.ModelSerializer):
    class Meta:
        model = InterviewFeedback
        fields = [
            "id",
            "ai_configured",
            "technical_score",
            "communication_score",
            "clarity_score",
            "completeness_score",
            "problem_solving_score",
            "feedback_summary",
            "strengths",
            "improvements",
        ]


class InterviewAnswerSerializer(serializers.ModelSerializer):
    feedback = InterviewFeedbackSerializer(read_only=True)

    class Meta:
        model = InterviewAnswer
        fields = ["id", "answer_text", "audio_transcript", "duration_seconds", "feedback", "created_at"]


class InterviewQuestionSerializer(serializers.ModelSerializer):
    answer = InterviewAnswerSerializer(read_only=True)

    class Meta:
        model = InterviewQuestion
        fields = ["id", "order", "category", "question_text", "expected_topics", "answer"]


class InterviewReportSerializer(serializers.ModelSerializer):
    class Meta:
        model = InterviewReport
        fields = [
            "id",
            "ai_configured",
            "overall_score",
            "technical_score",
            "communication_score",
            "strengths",
            "weaknesses",
            "suggested_improvements",
            "recommended_practice_topics",
            "summary_message",
            "created_at",
        ]


class InterviewSessionSerializer(serializers.ModelSerializer):
    questions = InterviewQuestionSerializer(many=True, read_only=True)
    report = InterviewReportSerializer(read_only=True)

    class Meta:
        model = InterviewSession
        fields = [
            "id",
            "job_role",
            "experience_level",
            "interview_type",
            "difficulty",
            "duration_minutes",
            "status",
            "total_questions",
            "current_question_index",
            "source",
            "questions",
            "report",
            "created_at",
            "completed_at",
        ]


class StartInterviewSerializer(serializers.Serializer):
    job_role = serializers.CharField(max_length=120)
    experience_level = serializers.CharField(max_length=50, default="fresher")
    interview_type = serializers.CharField(max_length=80)
    difficulty = serializers.ChoiceField(choices=["easy", "medium", "hard"], default="medium")
    duration_minutes = serializers.IntegerField(min_value=5, max_value=90, default=20)
    question_count = serializers.IntegerField(min_value=1, max_value=15, default=5)


class SubmitInterviewAnswerSerializer(serializers.Serializer):
    question_id = serializers.UUIDField()
    answer_text = serializers.CharField(min_length=1)
    audio_transcript = serializers.CharField(required=False, allow_blank=True, default="")
    duration_seconds = serializers.IntegerField(min_value=0, required=False, default=0)
