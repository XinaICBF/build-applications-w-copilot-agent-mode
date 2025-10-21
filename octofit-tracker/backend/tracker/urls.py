from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

# Create a router and register our viewsets with it
router = DefaultRouter()
router.register(r'users', views.UserViewSet, basename='user')
router.register(r'teams', views.TeamViewSet, basename='team')
router.register(r'activities', views.ActivityViewSet, basename='activity')
router.register(r'workouts', views.WorkoutViewSet, basename='workout')
router.register(r'leaderboard', views.LeaderboardViewSet, basename='leaderboard')

urlpatterns = [
    path('api/', include(router.urls)),
    path('api/users/<int:user_id>/stats/', views.UserStatsView.as_view(), name='user-stats'),
    path('api/teams/<str:team_id>/leaderboard/', views.TeamLeaderboardView.as_view(), name='team-leaderboard'),
    path('api/leaderboard/global/', views.GlobalLeaderboardView.as_view(), name='global-leaderboard'),
]