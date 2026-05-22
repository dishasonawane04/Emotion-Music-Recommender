from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.http import JsonResponse
from django.conf import settings

from .models import UserProfile, EmotionHistory, Song
from .forms import SignUpForm
from .utils import detect_emotion_from_image
from .spotify_utils import get_spotify_recommendations

import base64
import cv2
import numpy as np
from deepface import DeepFace

import spotipy
from spotipy.oauth2 import SpotifyOAuth


# -------------------------
# HOME
# -------------------------
def home(request):
    return render(request, 'home.html')


# -------------------------
# AUTH
# -------------------------
def signup_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        email = request.POST.get("email")
        password1 = request.POST.get("password1")
        password2 = request.POST.get("password2")

        if password1 != password2:
            return render(request, "signup.html", {"error": "Passwords do not match"})

        if User.objects.filter(username=username).exists():
            return render(request, "signup.html", {"error": "Username already exists"})

        User.objects.create_user(username=username, email=email, password=password1)
        return redirect("login")

    return render(request, "signup.html")


def login_view(request):
    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            login(request, form.get_user())
            return redirect("home")
    else:
        form = AuthenticationForm()

    return render(request, "login.html", {"form": form})


def logout_user(request):
    logout(request)
    return redirect("home")


# -------------------------
# PROFILE / HISTORY
# -------------------------
@login_required
def profile_view(request):
    profile = UserProfile.objects.filter(user=request.user).first()
    return render(request, "profile.html", {"profile": profile})


@login_required
def history_view(request):
    history = EmotionHistory.objects.filter(user=request.user).order_by("-timestamp")
    return render(request, "history.html", {"history": history})


# -------------------------
# EMOTION DETECTION PAGE
# -------------------------
def detect_view(request):
    return render(request, "detect.html")


# -------------------------
# EMOTION ANALYSIS + RECOMMENDATION
# -------------------------
def analyze_emotion(request):

    if request.method != "POST":
        return JsonResponse({"error": "POST required"}, status=400)

    # ---------------------------
    # GET FRAME FROM BASE64 IMAGE
    # ---------------------------
    image_data = request.POST.get("image")
    if not image_data:
        return JsonResponse({"error": "No image received"}, status=400)

    try:
        img_bytes = base64.b64decode(image_data.split(",")[1])
        img_np = np.frombuffer(img_bytes, np.uint8)
        frame = cv2.imdecode(img_np, cv2.IMREAD_COLOR)
    except:
        return JsonResponse({"error": "Invalid image format"}, status=400)

    # ---------------------------
    # SAFE EMOTION DETECTION
    # ---------------------------
    try:
        result = DeepFace.analyze(frame, actions=["emotion"], enforce_detection=False)

        # DeepFace returns dict or list → handle both
        if isinstance(result, list):
            result = result[0]

        emotion = result.get("dominant_emotion", "neutral")

    except Exception as e:
        print("❌ Emotion detection failed:", e)
        emotion = "neutral"   # fallback so recommendations still work

    # ---------------------------
    # GET SONGS
    # ---------------------------
    tracks = get_spotify_recommendations(emotion, request)

    # ---------------------------
    # SAVE TO HISTORY
    # ---------------------------
    if request.user.is_authenticated:
        EmotionHistory.objects.create(
            user=request.user,
            detected_emotion=emotion
        )

    return JsonResponse({
        "emotion": emotion,
        "songs": tracks
    })


# -------------------------
# SONG RECOMMENDATIONS PAGE
# -------------------------
def recommend_view(request):
    emotion = request.GET.get("emotion", "")
    songs = Song.objects.filter(emotion__iexact=emotion)
    return render(request, "recommendations.html", {"emotion": emotion, "songs": songs})

def recommend_music(request, emotion):
    songs_qs = Song.objects.filter(emotion=emotion)

    songs = []
    for s in songs_qs:
        songs.append({
            "title": s.title,          # song name
            "artist": s.artist,        # artist name
            "url": s.spotify_url,      # spotify link
            "image": s.image.url if s.image else None  # album art (optional)
        })

    return render(
        request,
        "recommendations.html",
        {
            "emotion": emotion,
            "songs": songs
        }
    )



# -------------------------
# SPOTIFY AUTH
# -------------------------
def spotify_login(request):

    sp_oauth = SpotifyOAuth(
        client_id=settings.SPOTIFY_CLIENT_ID,
        client_secret=settings.SPOTIFY_CLIENT_SECRET,
        redirect_uri=settings.SPOTIFY_REDIRECT_URI,
        scope="user-read-private playlist-read-private"
    )

    auth_url = sp_oauth.get_authorize_url()
    return redirect(auth_url)


def spotify_callback(request):
    sp_oauth = SpotifyOAuth(
        client_id=settings.SPOTIFY_CLIENT_ID,
        client_secret=settings.SPOTIFY_CLIENT_SECRET,
        redirect_uri=settings.SPOTIFY_REDIRECT_URI,
        scope="user-read-private user-read-email playlist-read-private"
    )

    code = request.GET.get("code")
    token_info = sp_oauth.get_access_token(code)

    # SAVE TOKEN CORRECTLY
    request.session["access_token"] = token_info["access_token"]

    return redirect("detect")
