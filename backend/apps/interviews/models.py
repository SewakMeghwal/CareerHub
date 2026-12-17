from django.conf import settings
from django.db import models

from apps.core.models import TimeStampedUUIDModel


class InterviewBankQuestion(TimeStampedUUIDModel):
    """Admin-managed curated interview question bank across categories and difficulties."""

    class Difficulty(models.TextChoices):
        EASY = "easy", "Easy"
        MEDIUM = "medium", "Medium"
        HARD = "hard", "Hard"

    category = models.CharField(max_length=80, db_index=True)
    difficulty = models.CharField(max_length=20, choices=Difficulty.choices, default=Difficulty.MEDIUM)
    question_text = models.TextField()
    expected_topics = models.JSONField(default=list, blank=True)
    sample_answer_guide = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["category", "difficulty", "created_at"]

    def __str__(self):
        return f"[{self.category}] {self.question_text[:60]}"


class InterviewSession(TimeStampedUUIDModel):
    class Status(models.TextChoices):
        IN_PROGRESS = "in_progress", "In Progress"
        COMPLETED = "completed", "Completed"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="interview_sessions",
    )
    job_role = models.CharField(max_length=120)
    experience_level = models.CharField(max_length=50)
    interview_type = models.CharField(max_length=80, db_index=True)
    difficulty = models.CharField(max_length=20, default="medium")
    duration_minutes = models.PositiveSmallIntegerField(default=20)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.IN_PROGRESS)
    total_questions = models.PositiveSmallIntegerField(default=5)
    current_question_index = models.PositiveSmallIntegerField(default=0)
    source = models.CharField(max_length=30, default="curated_bank")
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.user.email} - {self.interview_type} ({self.status})"


class InterviewQuestion(TimeStampedUUIDModel):
    session = models.ForeignKey(
        InterviewSession,
        on_delete=models.CASCADE,
        related_name="questions",
    )
    order = models.PositiveSmallIntegerField(default=1)
    category = models.CharField(max_length=80)
    question_text = models.TextField()
    expected_topics = models.JSONField(default=list, blank=True)

    class Meta:
        ordering = ["order"]
        unique_together = [("session", "order")]


class InterviewAnswer(TimeStampedUUIDModel):
    question = models.OneToOneField(
        InterviewQuestion,
        on_delete=models.CASCADE,
        related_name="answer",
    )
    answer_text = models.TextField()
    audio_transcript = models.TextField(blank=True)
    duration_seconds = models.PositiveIntegerField(default=0)


class InterviewFeedback(TimeStampedUUIDModel):
    answer = models.OneToOneField(
        InterviewAnswer,
        on_delete=models.CASCADE,
        related_name="feedback",
    )
    ai_configured = models.BooleanField(default=True)
    technical_score = models.PositiveSmallIntegerField(null=True, blank=True)
    communication_score = models.PositiveSmallIntegerField(null=True, blank=True)
    clarity_score = models.PositiveSmallIntegerField(null=True, blank=True)
    completeness_score = models.PositiveSmallIntegerField(null=True, blank=True)
    problem_solving_score = models.PositiveSmallIntegerField(null=True, blank=True)
    feedback_summary = models.TextField(blank=True)
    strengths = models.JSONField(default=list, blank=True)
    improvements = models.JSONField(default=list, blank=True)


class InterviewReport(TimeStampedUUIDModel):
    session = models.OneToOneField(
        InterviewSession,
        on_delete=models.CASCADE,
        related_name="report",
    )
    ai_configured = models.BooleanField(default=True)
    overall_score = models.PositiveSmallIntegerField(null=True, blank=True)
    technical_score = models.PositiveSmallIntegerField(null=True, blank=True)
    communication_score = models.PositiveSmallIntegerField(null=True, blank=True)
    strengths = models.JSONField(default=list, blank=True)
    weaknesses = models.JSONField(default=list, blank=True)
    suggested_improvements = models.JSONField(default=list, blank=True)
    recommended_practice_topics = models.JSONField(default=list, blank=True)
    summary_message = models.TextField(blank=True)
