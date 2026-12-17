from django.contrib import admin

from .models import (
    Resume,
    ResumeAnalysis,
    ResumeEducation,
    ResumeExperience,
    ResumeProject,
    ResumeSkill,
    ResumeTemplate,
)

admin.site.register(ResumeTemplate)
admin.site.register(Resume)
admin.site.register(ResumeExperience)
admin.site.register(ResumeEducation)
admin.site.register(ResumeProject)
admin.site.register(ResumeSkill)
admin.site.register(ResumeAnalysis)
