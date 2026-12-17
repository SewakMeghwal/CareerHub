from django.contrib import admin

from .models import AIUsageLog


@admin.register(AIUsageLog)
class AIUsageLogAdmin(admin.ModelAdmin):
    list_display = ["user", "feature", "provider", "model", "total_tokens", "success", "created_at"]
    list_filter = ["feature", "provider", "success"]
