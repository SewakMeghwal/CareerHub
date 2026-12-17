from django.contrib import admin

from .models import (
    InterviewAnswer,
    InterviewBankQuestion,
    InterviewFeedback,
    InterviewQuestion,
    InterviewReport,
    InterviewSession,
)

admin.site.register(InterviewBankQuestion)
admin.site.register(InterviewSession)
admin.site.register(InterviewQuestion)
admin.site.register(InterviewAnswer)
admin.site.register(InterviewFeedback)
admin.site.register(InterviewReport)
