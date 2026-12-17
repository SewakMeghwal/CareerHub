from django.contrib import admin

from .models import Course, CourseCategory, Lesson, Question, Quiz

admin.site.register(CourseCategory)
admin.site.register(Course)
admin.site.register(Lesson)
admin.site.register(Quiz)
admin.site.register(Question)
