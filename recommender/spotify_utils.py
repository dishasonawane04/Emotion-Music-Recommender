import spotipy
from spotipy.oauth2 import SpotifyOAuth
from django.conf import settings

# Emotion → Search Query Mapping
EMOTION_TO_QUERY = {
    "happy": "happy upbeat",
    "sad": "sad emotional",
    "angry": "rock metal",
    "surprise": "party dance",
    "neutral": "chill relaxing",
    "disgust": "calm soft",
    "fear": "calm ambient instrumental",
}

# -------------------------------
# CHECK TOKEN IN SESSION
# -------------------------------
def get_token(request):
    token = request.session.get("access_token")
    if not token:
        print("⚠ No Spotify token found in session.")
        return None
    return token


# -------------------------------
# MAIN FUNCTION: GET SONGS
# -------------------------------
def get_spotify_recommendations(emotion, request):
    try:
        # 1. Get token
        token = get_token(request)
        if not token:
            return []

        # 2. Authenticate Spotify client
        sp = spotipy.Spotify(auth=token)

        # 3. Convert emotion → search keyword
        query = EMOTION_TO_QUERY.get(emotion, "pop")

        print(f"🔍 Searching Spotify for: {query}")

        results = sp.search(q=query, type="track", limit=10)
        tracks = results.get("tracks", {}).get("items", [])

        songs = []
        for t in tracks:
            songs.append({
                "name": t["name"],                                 # FIXED
                "artist": t["artists"][0]["name"],                  # FIXED
                "url": t["external_urls"]["spotify"],
                "image": (
                    t["album"]["images"][0]["url"]
                    if t["album"]["images"]
                    else None
                ),                                                  # NEW: For UI image
            })

        print(f"🎵 Found {len(songs)} songs on Spotify!")
        return songs

    except Exception as e:
        print(" Spotify Error:", e)
        return []
