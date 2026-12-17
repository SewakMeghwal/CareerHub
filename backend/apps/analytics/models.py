from django.conf import settings
from django.db import models

from apps.core.models import TimeStampedUUIDModel


class UserActivity(TimeStampedUUIDModel):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="activities",
    )
    activity_type = models.CharField(max_length=60, db_index=True)
    description = models.CharField(max_length=255)
    metadata = models.JSONField(default=dict, blank=True)

    class Meta:
        verbose_name_plural = "User Activities"
        ordering = ["-created_at"]


class CareerProgress(TimeStampedUUIDModel):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="career_progress",
    )
    readiness_score = models.PositiveSmallIntegerField(default=0)
    skills_count = models.PositiveSmallIntegerField(default=0)
    courses_completed = models.PositiveSmallIntegerField(default=0)
    interviews_completed = models.PositiveSmallIntegerField(default=0)
    coding_solved = models.PositiveIntegerField(default=0)
