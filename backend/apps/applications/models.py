from django.conf import settings
from django.db import models
from django.utils import timezone

from apps.core.models import TimeStampedUUIDModel
from apps.core.validators import validate_resume_file
from apps.jobs.models import Job


class JobApplication(TimeStampedUUIDModel):
    """Job application lifecycle tracking from applied to selected/rejected/withdrawn."""

    class Status(models.TextChoices):
        APPLIED = "applied", "Applied"
        UNDER_REVIEW = "under_review", "Under Review"
        SHORTLISTED = "shortlisted", "Shortlisted"
        INTERVIEW_SCHEDULED = "interview_scheduled", "Interview Scheduled"
        REJECTED = "rejected", "Rejected"
        SELECTED = "selected", "Selected"
        WITHDRAWN = "withdrawn", "Withdrawn"

    job = models.ForeignKey(Job, on_delete=models.CASCADE, related_name="applications")
    applicant = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="job_applications",
    )
    resume_file = models.FileField(
        upload_to="application_resumes/",
        blank=True,
        null=True,
        validators=[validate_resume_file],
    )
    resume_id = models.UUIDField(null=True, blank=True, help_text="Optional linked Resume ID from Resume Builder")
    cover_letter = models.TextField(blank=True)
    status = models.CharField(
        max_length=30,
        choices=Status.choices,
        default=Status.APPLIED,
        db_index=True,
    )
    recruiter_notes = models.TextField(blank=True)
    interview_scheduled_at = models.DateTimeField(null=True, blank=True)
    interview_meeting_link = models.URLField(blank=True)
    status_history = models.JSONField(default=list, blank=True)

    class Meta:
        unique_together = [("job", "applicant")]
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["applicant", "status"]),
            models.Index(fields=["job", "status"]),
        ]

    def record_status_change(self, new_status, note=""):
        history = list(self.status_history or [])
        history.append(
            {
                "status": new_status,
                "timestamp": timezone.now().isoformat(),
                "note": note,
            }
        )
        self.status_history = history
        self.status = new_status

    def __str__(self):
        return f"{self.applicant.email} -> {self.job.title} ({self.status})"
