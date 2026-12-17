from django.contrib import admin

from .models import Certificate, CourseBookmark, Enrollment, LessonProgress, QuizAttempt

admin.site.register(Enrollment)
admin.site.register(LessonProgress)
admin.site.register(CourseBookmark)
admin.site.register(QuizAttempt)
admin.site.register(Certificate)
