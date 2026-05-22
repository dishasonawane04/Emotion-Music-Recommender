from django.contrib import admin
from .models import UserProfile, EmotionHistory,Song

admin.site.register(UserProfile)
admin.site.register(EmotionHistory)
admin.site.register(Song)