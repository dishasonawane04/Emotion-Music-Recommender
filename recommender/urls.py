from django.urls import path
from . import views
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('', views.home, name='home'),

    path('signup/', views.signup_view, name='signup'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_user, name='logout'),

    path('profile/', views.profile_view, name='profile'),
    path('history/', views.history_view, name='history'),

    path('detect/', views.detect_view, name='detect'),
    path('api/analyze_emotion/', views.analyze_emotion, name='api_analyze_emotion'),

    path('recommendations/', views.recommend_view, name='recommendations'),
    path('recommend/<str:emotion>/', views.recommend_music, name='recommend_music'),

    # SPOTIFY LOGIN
    path("spotify/login/", views.spotify_login, name="spotify-login"),
    path("spotify/callback/", views.spotify_callback, name="spotify-callback"),
]
