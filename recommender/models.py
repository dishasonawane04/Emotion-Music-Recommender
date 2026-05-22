from django.db import models
from django.contrib.auth.models import User


# -------------------------
# USER PROFILE
# -------------------------
class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    profile_image = models.ImageField(upload_to='profile_pics/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.user.username


# -------------------------
# EMOTION HISTORY
# -------------------------
class EmotionHistory(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    detected_emotion = models.CharField(max_length=50)
    recommended_song = models.CharField(max_length=200, blank=True, null=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.detected_emotion}"


# -------------------------
# SONG MODEL (ONLY ONE ✅)
# -------------------------
class Song(models.Model):
    EMOTION_CHOICES = [
        ('happy', 'Happy'),
        ('sad', 'Sad'),
        ('angry', 'Angry'),
        ('surprise', 'Surprise'),
        ('neutral', 'Neutral'),
        ('fear', 'Fear'),
        ('disgust', 'Disgust'),
    ]

    title = models.CharField(max_length=200)
    artist = models.CharField(max_length=200, blank=True)
    emotion = models.CharField(max_length=50, choices=EMOTION_CHOICES)
    spotify_url = models.URLField(blank=True, null=True)
    image = models.ImageField(upload_to="songs/", blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} — {self.artist}"
