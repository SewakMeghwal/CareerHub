from django.contrib import admin

from .models import CareerProgress, UserActivity

admin.site.register(UserActivity)
admin.site.register(CareerProgress)
