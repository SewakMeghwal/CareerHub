from django.contrib import admin

from .models import JobApplication


@admin.register(JobApplication)
class JobApplicationAdmin(admin.ModelAdmin):
    list_display = ["job", "applicant", "status", "interview_scheduled_at", "created_at"]
    list_filter = ["status"]
    search_fields = ["job__title", "applicant__email"]
