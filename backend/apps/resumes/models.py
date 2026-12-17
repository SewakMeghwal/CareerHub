from django.conf import settings
from django.db import models

from apps.core.models import TimeStampedUUIDModel


class ResumeTemplate(TimeStampedUUIDModel):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    accent_color = models.CharField(max_length=20, default="#4F46E5")
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Resume(TimeStampedUUIDModel):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="resumes",
    )
    title = models.CharField(max_length=150, default="Software Engineer Resume")
    template = models.ForeignKey(
        ResumeTemplate,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="resumes",
    )
    full_name = models.CharField(max_length=150)
    email = models.EmailField()
    phone = models.CharField(max_length=25, blank=True)
    location = models.CharField(max_length=120, blank=True)
    headline = models.CharField(max_length=180, blank=True)
    summary = models.TextField(blank=True)
    linkedin_url = models.URLField(blank=True)
    github_url = models.URLField(blank=True)
    portfolio_url = models.URLField(blank=True)
    certifications = models.JSONField(default=list, blank=True)
    achievements = models.JSONField(default=list, blank=True)
    languages = models.JSONField(default=list, blank=True)
    is_primary = models.BooleanField(default=False)

    class Meta:
        ordering = ["-is_primary", "-updated_at"]

    def __str__(self):
        return f"{self.title} ({self.user.email})"


class ResumeExperience(TimeStampedUUIDModel):
    resume = models.ForeignKey(Resume, on_delete=models.CASCADE, related_name="experiences")
    order = models.PositiveSmallIntegerField(default=1)
    company_name = models.CharField(max_length=180)
    job_title = models.CharField(max_length=150)
    location = models.CharField(max_length=120, blank=True)
    start_date = models.CharField(max_length=30)
    end_date = models.CharField(max_length=30, blank=True)
    is_current = models.BooleanField(default=False)
    description = models.TextField(blank=True)

    class Meta:
        ordering = ["order", "created_at"]


class ResumeEducation(TimeStampedUUIDModel):
    resume = models.ForeignKey(Resume, on_delete=models.CASCADE, related_name="educations")
    order = models.PositiveSmallIntegerField(default=1)
    institution = models.CharField(max_length=200)
    degree = models.CharField(max_length=150)
    field_of_study = models.CharField(max_length=150, blank=True)
    start_year = models.CharField(max_length=10)
    end_year = models.CharField(max_length=10, blank=True)
    grade = models.CharField(max_length=50, blank=True)

    class Meta:
        ordering = ["order", "created_at"]


class ResumeProject(TimeStampedUUIDModel):
    resume = models.ForeignKey(Resume, on_delete=models.CASCADE, related_name="projects")
    order = models.PositiveSmallIntegerField(default=1)
    title = models.CharField(max_length=160)
    tech_stack = models.CharField(max_length=250, blank=True)
    url = models.URLField(blank=True)
    description = models.TextField(blank=True)

    class Meta:
        ordering = ["order", "created_at"]


class ResumeSkill(TimeStampedUUIDModel):
    resume = models.ForeignKey(Resume, on_delete=models.CASCADE, related_name="skills")
    name = models.CharField(max_length=80)
    category = models.CharField(max_length=60, blank=True)

    class Meta:
        ordering = ["name"]


class ResumeAnalysis(TimeStampedUUIDModel):
    resume = models.ForeignKey(Resume, on_delete=models.CASCADE, related_name="analyses")
    target_job_description = models.TextField(blank=True)
    ats_score = models.PositiveSmallIntegerField(default=0)
    missing_keywords = models.JSONField(default=list, blank=True)
    suggestions = models.JSONField(default=list, blank=True)
    improved_summary = models.TextField(blank=True)
    raw_feedback = models.JSONField(default=dict, blank=True)

    class Meta:
        ordering = ["-created_at"]
