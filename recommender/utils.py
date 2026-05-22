from deepface import DeepFace
import cv2
import numpy as np


# --------------------------
# SPOTIFY REDIRECT
# --------------------------
def get_spotify_recommendations(emotion, request):
    """This redirects all music requests to spotify_utils.py"""
    from .spotify_utils import get_spotify_recommendations as real_spotify_function
    return real_spotify_function(emotion, request)


# --------------------------
# YOUTUBE FALLBACK
# --------------------------
YOUTUBE_FALLBACK = {
    "happy": [
        {"title": "Pharrell Williams - Happy", "url": "https://www.youtube.com/watch?v=ZbZSe6N_BXs"},
        {"title": "Justin Timberlake - Can't Stop The Feeling", "url": "https://www.youtube.com/watch?v=ru0K8uYEZWw"},
    ],
    "sad": [
        {"title": "Adele - Someone Like You", "url": "https://www.youtube.com/watch?v=hLQl3WQQoQ0"},
        {"title": "Lewis Capaldi - Someone You Loved", "url": "https://www.youtube.com/watch?v=zABLecsR5UE"},
    ],
    "angry": [
        {"title": "Linkin Park - Numb", "url": "https://www.youtube.com/watch?v=kXYiU_JCYtU"},
        {"title": "Imagine Dragons - Believer", "url": "https://www.youtube.com/watch?v=7wtfhZwyrcc"},
    ],
    "fear": [
        {"title": "Aurora - Runaway", "url": "https://www.youtube.com/watch?v=d_HlPboLRL8"},
        {"title": "Billie Eilish - Everything I Wanted", "url": "https://www.youtube.com/watch?v=EgBJmlPo8Xw"},
    ],
    "surprise": [
        {"title": "Zedd - Clarity", "url": "https://www.youtube.com/watch?v=IxxstCcJlsc"},
        {"title": "Calvin Harris - This Is What You Came For", "url": "https://www.youtube.com/watch?v=kOkQ4T5WO9E"},
    ],
    "neutral": [
        {"title": "Lofi Hip Hop - Chill Beats", "url": "https://www.youtube.com/watch?v=jfKfPfyJRdk"},
        {"title": "Chillhop - Rainy Jazz", "url": "https://www.youtube.com/watch?v=DSGyEsJ17cI"},
    ],
    "disgust": [
        {"title": "Soft Lofi Mix", "url": "https://www.youtube.com/watch?v=lTRiuFIWV54"},
        {"title": "Calm Piano Music", "url": "https://www.youtube.com/watch?v=1ZYbU82GVz4"},
    ],
}


def get_youtube_fallback(emotion):
    """Return fallback YouTube songs when Spotify fails."""
    return YOUTUBE_FALLBACK.get(emotion.lower(), YOUTUBE_FALLBACK["neutral"])


# --------------------------
# EMOTION DETECTION
# --------------------------
def detect_emotion_from_image(frame):
    """DeepFace emotion detection"""
    try:
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        result = DeepFace.analyze(rgb_frame, actions=['emotion'], enforce_detection=False)

        if isinstance(result, list):
            result = result[0]

        return result.get("dominant_emotion", "neutral")

    except Exception as e:
        print("DeepFace error:", e)
        return "neutral"
