import secrets
from django.conf import settings
from django.db import models
from django.utils import timezone

from apps.core.models import TimeStampedUUIDModel
from apps.courses.models import Course, Lesson, Quiz


class Enrollment(TimeStampedUUIDModel):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="enrollments",
    )
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="enrollments")
    progress_pct = models.PositiveSmallIntegerField(default=0)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        unique_together = [("user", "course")]
        ordering = ["-updated_at"]

    def recalculate_progress(self):
        total = self.course.lessons.count()
        if total == 0:
            self.progress_pct = 100
        else:
            completed = self.lesson_progress.filter(is_completed=True).count()
            self.progress_pct = min(100, int(round((completed / total) * 100)))
        if self.progress_pct >= 100 and not self.completed_at:
            self.completed_at = timezone.now()
        self.save(update_fields=["progress_pct", "completed_at", "updated_at"])
        return self.progress_pct

    def __str__(self):
        return f"{self.user.email} -> {self.course.title} ({self.progress_pct}%)"


class LessonProgress(TimeStampedUUIDModel):
    enrollment = models.ForeignKey(
        Enrollment,
        on_delete=models.CASCADE,
        related_name="lesson_progress",
    )
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name="user_progress")
    is_completed = models.BooleanField(default=False)
    watched_seconds = models.PositiveIntegerField(default=0)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        unique_together = [("enrollment", "lesson")]

    def __str__(self):
        return f"{self.enrollment.user.email} - {self.lesson.title}"


class CourseBookmark(TimeStampedUUIDModel):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="course_bookmarks",
    )
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="bookmarks")

    class Meta:
        unique_together = [("user", "course")]


class QuizAttempt(TimeStampedUUIDModel):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="quiz_attempts",
    )
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name="attempts")
    score_pct = models.PositiveSmallIntegerField(default=0)
    correct_count = models.PositiveSmallIntegerField(default=0)
    total_questions = models.PositiveSmallIntegerField(default=0)
    passed = models.BooleanField(default=False)
    answers = models.JSONField(default=dict, blank=True)

    class Meta:
        ordering = ["-created_at"]


class Certificate(TimeStampedUUIDModel):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="certificates",
    )
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="certificates")
    certificate_code = models.CharField(max_length=40, unique=True, blank=True)
    issued_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = [("user", "course")]
        ordering = ["-issued_at"]

    def save(self, *args, **kwargs):
        if not self.certificate_code:
            self.certificate_code = f"CH-{secrets.token_hex(5).upper()}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.certificate_code} - {self.user.email}"
