from django.contrib import admin

from .models import Company, Job, JobCategory, JobSkill, SavedJob


@admin.register(Company)
class CompanyAdmin(admin.ModelAdmin):
    list_display = ["name", "owner", "industry", "location", "is_verified"]
    search_fields = ["name", "location"]


@admin.register(Job)
class JobAdmin(admin.ModelAdmin):
    list_display = ["title", "company", "employment_type", "work_mode", "is_featured", "is_published"]
    list_filter = ["employment_type", "work_mode", "is_featured", "is_published"]
    search_fields = ["title", "company__name", "location"]


admin.site.register(JobCategory)
admin.site.register(JobSkill)
admin.site.register(SavedJob)
