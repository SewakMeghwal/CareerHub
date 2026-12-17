from django.conf import settings
from django.db import models
from django.utils.text import slugify

from apps.core.models import TimeStampedUUIDModel


class CodingTopic(TimeStampedUUIDModel):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=120, unique=True, blank=True)
    description = models.TextField(blank=True)

    class Meta:
        ordering = ["name"]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class CodingQuestion(TimeStampedUUIDModel):
    class QuestionType(models.TextChoices):
        CODING = "coding", "Coding Challenge"
        MCQ = "mcq", "Multiple Choice"

    class Difficulty(models.TextChoices):
        EASY = "easy", "Easy"
        MEDIUM = "medium", "Medium"
        HARD = "hard", "Hard"

    topic = models.ForeignKey(
        CodingTopic,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="questions",
    )
    title = models.CharField(max_length=200, db_index=True)
    slug = models.SlugField(max_length=230, unique=True, blank=True)
    question_type = models.CharField(
        max_length=20,
        choices=QuestionType.choices,
        default=QuestionType.CODING,
        db_index=True,
    )
    language_category = models.CharField(
        max_length=40,
        default="Python",
        db_index=True,
        help_text="Primary language category: Python, Java, C++, JavaScript, SQL",
    )
    difficulty = models.CharField(
        max_length=20,
        choices=Difficulty.choices,
        default=Difficulty.EASY,
        db_index=True,
    )
    description = models.TextField()
    input_format = models.TextField(blank=True)
    output_format = models.TextField(blank=True)
    constraints = models.TextField(blank=True)
    example_input = models.TextField(blank=True)
    example_output = models.TextField(blank=True)
    starter_code = models.JSONField(default=dict, blank=True)
    mcq_options = models.JSONField(default=list, blank=True)
    mcq_correct_index = models.PositiveSmallIntegerField(null=True, blank=True)
    explanation = models.TextField(blank=True)
    points = models.PositiveSmallIntegerField(default=10)
    is_published = models.BooleanField(default=True, db_index=True)

    class Meta:
        ordering = ["difficulty", "created_at"]

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.title) or "problem"
            self.slug = f"{base}-{str(self.id)[:8]}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"[{self.language_category}] {self.title}"


class CodingTestCase(TimeStampedUUIDModel):
    question = models.ForeignKey(
        CodingQuestion,
        on_delete=models.CASCADE,
        related_name="test_cases",
    )
    input_data = models.TextField(blank=True)
    expected_output = models.TextField()
    is_sample = models.BooleanField(default=True)
    order = models.PositiveSmallIntegerField(default=1)

    class Meta:
        ordering = ["order"]


class CodingSubmission(TimeStampedUUIDModel):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        ACCEPTED = "accepted", "Accepted"
        WRONG_ANSWER = "wrong_answer", "Wrong Answer"
        RUNTIME_ERROR = "runtime_error", "Runtime Error"
        EXECUTION_UNAVAILABLE = "execution_unavailable", "Sandbox Unavailable"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="coding_submissions",
    )
    question = models.ForeignKey(
        CodingQuestion,
        on_delete=models.CASCADE,
        related_name="submissions",
    )
    language = models.CharField(max_length=40, default="python")
    source_code = models.TextField(blank=True)
    selected_option = models.PositiveSmallIntegerField(null=True, blank=True)
    status = models.CharField(
        max_length=30,
        choices=Status.choices,
        default=Status.PENDING,
        db_index=True,
    )
    passed_test_cases = models.PositiveSmallIntegerField(default=0)
    total_test_cases = models.PositiveSmallIntegerField(default=0)
    runtime_ms = models.PositiveIntegerField(null=True, blank=True)
    execution_output = models.TextField(blank=True)

    class Meta:
        ordering = ["-created_at"]


class CodingBookmark(TimeStampedUUIDModel):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="coding_bookmarks",
    )
    question = models.ForeignKey(
        CodingQuestion,
        on_delete=models.CASCADE,
        related_name="bookmarks",
    )

    class Meta:
        unique_together = [("user", "question")]


class UserCodingProgress(TimeStampedUUIDModel):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="coding_progress",
    )
    total_solved = models.PositiveIntegerField(default=0)
    easy_solved = models.PositiveIntegerField(default=0)
    medium_solved = models.PositiveIntegerField(default=0)
    hard_solved = models.PositiveIntegerField(default=0)
    total_points = models.PositiveIntegerField(default=0)
    current_streak_days = models.PositiveIntegerField(default=0)

    def __str__(self):
        return f"{self.user.email}: {self.total_solved} solved ({self.total_points} pts)"
