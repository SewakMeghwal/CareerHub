from django.conf import settings
from django.db import models

from apps.core.models import TimeStampedUUIDModel
from apps.core.validators import validate_image_file


class UserProfile(TimeStampedUUIDModel):
    """Comprehensive profile information for job seekers, recruiters, and admins."""

    class ExperienceLevel(models.TextChoices):
        FRESHER = "fresher", "Fresher (0-1 yrs)"
        JUNIOR = "junior", "Junior (1-3 yrs)"
        MID = "mid", "Mid-Level (3-6 yrs)"
        SENIOR = "senior", "Senior (6+ yrs)"

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="profile",
    )
    full_name = models.CharField(max_length=150, blank=True)
    phone = models.CharField(max_length=20, blank=True)
    avatar = models.ImageField(
        upload_to="avatars/",
        blank=True,
        null=True,
        validators=[validate_image_file],
    )
    headline = models.CharField(max_length=200, blank=True)
    bio = models.TextField(blank=True)
    location = models.CharField(max_length=120, blank=True)
    country = models.CharField(max_length=80, default="India")
    currency = models.CharField(max_length=10, default="INR")
    experience_level = models.CharField(
        max_length=20,
        choices=ExperienceLevel.choices,
        default=ExperienceLevel.FRESHER,
    )
    years_of_experience = models.DecimalField(max_digits=4, decimal_places=1, default=0)
    preferred_job_role = models.CharField(max_length=120, blank=True)
    expected_salary = models.PositiveIntegerField(
        null=True, blank=True, help_text="Annual expected CTC in default currency (INR)"
    )
    career_interests = models.JSONField(default=list, blank=True)
    linkedin_url = models.URLField(blank=True)
    github_url = models.URLField(blank=True)
    portfolio_url = models.URLField(blank=True)
    onboarding_completed = models.BooleanField(default=False)

    class Meta:
        ordering = ["-updated_at"]

    @property
    def profile_completion_pct(self):
        checks = [
            bool(self.full_name.strip()),
            bool(self.phone.strip()),
            bool(self.location.strip()),
            bool(self.headline.strip() or self.bio.strip()),
            bool(self.preferred_job_role.strip()),
            bool(self.expected_salary),
            bool(self.linkedin_url or self.github_url or self.portfolio_url),
            self.skills.exists(),
            self.educations.exists(),
            self.experiences.exists() or self.experience_level == self.ExperienceLevel.FRESHER,
        ]
        return int(round((sum(checks) / len(checks)) * 100))

    def __str__(self):
        return f"Profile<{self.user.email}>"


class UserSkill(TimeStampedUUIDModel):
    class Proficiency(models.TextChoices):
        BEGINNER = "beginner", "Beginner"
        INTERMEDIATE = "intermediate", "Intermediate"
        ADVANCED = "advanced", "Advanced"
        EXPERT = "expert", "Expert"

    profile = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name="skills")
    name = models.CharField(max_length=80, db_index=True)
    proficiency = models.CharField(
        max_length=20,
        choices=Proficiency.choices,
        default=Proficiency.INTERMEDIATE,
    )
    years = models.DecimalField(max_digits=4, decimal_places=1, default=0)

    class Meta:
        unique_together = [("profile", "name")]
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} ({self.proficiency})"


class Education(TimeStampedUUIDModel):
    profile = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name="educations")
    institution = models.CharField(max_length=200)
    degree = models.CharField(max_length=150)
    field_of_study = models.CharField(max_length=150, blank=True)
    start_year = models.PositiveSmallIntegerField()
    end_year = models.PositiveSmallIntegerField(null=True, blank=True)
    is_current = models.BooleanField(default=False)
    grade = models.CharField(max_length=50, blank=True)

    class Meta:
        ordering = ["-start_year"]

    def __str__(self):
        return f"{self.degree} - {self.institution}"


class WorkExperience(TimeStampedUUIDModel):
    profile = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name="experiences")
    company_name = models.CharField(max_length=200)
    job_title = models.CharField(max_length=150)
    location = models.CharField(max_length=120, blank=True)
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)
    is_current = models.BooleanField(default=False)
    description = models.TextField(blank=True)

    class Meta:
        ordering = ["-start_date"]

    def __str__(self):
        return f"{self.job_title} at {self.company_name}"
