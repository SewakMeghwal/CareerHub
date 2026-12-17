from apps.courses.models import Course
from apps.jobs.models import Job


def recommend_jobs_for_user(user, limit: int = 10):
    """Rank published jobs by skill overlap, preferred role, and location from user's profile."""
    profile = getattr(user, "profile", None)
    user_skills = set()
    preferred_role = ""
    location = ""
    if profile:
        user_skills = {s.name.lower() for s in profile.skills.all()}
        preferred_role = (profile.preferred_job_role or "").lower()
        location = (profile.location or "").lower()

    jobs = list(
        Job.objects.filter(is_published=True)
        .select_related("company", "category")
        .prefetch_related("job_skills")[:100]
    )

    def score(job):
        pts = 0
        if job.is_featured:
            pts += 2
        job_skills = {s.name.lower() for s in job.job_skills.all()}
        pts += len(user_skills & job_skills) * 5
        if preferred_role and preferred_role in job.title.lower():
            pts += 6
        if location and location in job.location.lower():
            pts += 3
        return pts

    jobs.sort(key=score, reverse=True)
    return jobs[:limit]


def recommend_courses_for_user(user, limit: int = 10):
    """Rank published courses by profile skills and career interests."""
    profile = getattr(user, "profile", None)
    tokens = set()
    if profile:
        tokens.update(s.name.lower() for s in profile.skills.all())
        tokens.update(str(i).lower() for i in (profile.career_interests or []))
        if profile.preferred_job_role:
            tokens.update(profile.preferred_job_role.lower().split())

    courses = list(Course.objects.filter(is_published=True).select_related("category")[:80])

    def score(course):
        pts = 2 if course.is_featured else 0
        text = f"{course.title} {course.description} {course.category.name if course.category else ''}".lower()
        for tok in tokens:
            if len(tok) > 1 and tok in text:
                pts += 3
        return pts

    courses.sort(key=score, reverse=True)
    return courses[:limit]
