from django.contrib import admin

from .models import Education, UserProfile, UserSkill, WorkExperience


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ["user", "full_name", "location", "preferred_job_role", "onboarding_completed"]
    search_fields = ["user__email", "full_name", "location", "preferred_job_role"]


admin.site.register(UserSkill)
admin.site.register(Education)
admin.site.register(WorkExperience)
