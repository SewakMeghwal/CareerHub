from django.contrib import admin

from .models import (
    CodingBookmark,
    CodingQuestion,
    CodingSubmission,
    CodingTestCase,
    CodingTopic,
    UserCodingProgress,
)

admin.site.register(CodingTopic)
admin.site.register(CodingQuestion)
admin.site.register(CodingTestCase)
admin.site.register(CodingSubmission)
admin.site.register(CodingBookmark)
admin.site.register(UserCodingProgress)
