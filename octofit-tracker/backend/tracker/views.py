from django.shortcuts import render
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView
from django.db.models import Sum, Count, Max
from django.utils import timezone
from datetime import datetime, timedelta
from .models import User, Team, Activity, Workout, Leaderboard
from .serializers import (
    UserSerializer, TeamSerializer, ActivitySerializer, 
    WorkoutSerializer, WorkoutCreateSerializer, LeaderboardSerializer,
    UserStatsSerializer
)


class UserViewSet(viewsets.ModelViewSet):
    """ViewSet for User operations"""
    queryset = User.objects.all()
    serializer_class = UserSerializer

    @action(detail=True, methods=['get'])
    def workouts(self, request, pk=None):
        """Get workouts for a specific user"""
        user = self.get_object()
        workouts = Workout.objects.filter(user=user).order_by('-workout_date')
        serializer = WorkoutSerializer(workouts, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['get'])
    def teams(self, request, pk=None):
        """Get teams for a specific user"""
        user = self.get_object()
        teams = user.teams.all()
        serializer = TeamSerializer(teams, many=True)
        return Response(serializer.data)


class TeamViewSet(viewsets.ModelViewSet):
    """ViewSet for Team operations"""
    queryset = Team.objects.all()
    serializer_class = TeamSerializer

    @action(detail=True, methods=['post'])
    def join(self, request, pk=None):
        """Allow a user to join a team"""
        team = self.get_object()
        user_id = request.data.get('user_id')
        
        try:
            user = User.objects.get(id=user_id)
            team.members.add(user)
            return Response({'message': f'User {user.username} joined team {team.name}'})
        except User.DoesNotExist:
            return Response({'error': 'User not found'}, status=status.HTTP_404_NOT_FOUND)

    @action(detail=True, methods=['post'])
    def leave(self, request, pk=None):
        """Allow a user to leave a team"""
        team = self.get_object()
        user_id = request.data.get('user_id')
        
        try:
            user = User.objects.get(id=user_id)
            team.members.remove(user)
            return Response({'message': f'User {user.username} left team {team.name}'})
        except User.DoesNotExist:
            return Response({'error': 'User not found'}, status=status.HTTP_404_NOT_FOUND)


class ActivityViewSet(viewsets.ModelViewSet):
    """ViewSet for Activity operations"""
    queryset = Activity.objects.all()
    serializer_class = ActivitySerializer

    @action(detail=False, methods=['get'])
    def by_category(self, request):
        """Get activities grouped by category"""
        categories = Activity.objects.values('category').distinct()
        result = {}
        for cat in categories:
            category = cat['category']
            activities = Activity.objects.filter(category=category)
            result[category] = ActivitySerializer(activities, many=True).data
        return Response(result)


class WorkoutViewSet(viewsets.ModelViewSet):
    """ViewSet for Workout operations"""
    queryset = Workout.objects.all()
    
    def get_serializer_class(self):
        if self.action == 'create':
            return WorkoutCreateSerializer
        return WorkoutSerializer

    def perform_create(self, serializer):
        """Override create to update leaderboard when workout is created"""
        workout = serializer.save()
        self.update_leaderboard(workout.user)

    def update_leaderboard(self, user):
        """Update leaderboard stats for a user"""
        # Calculate user's total stats
        user_workouts = Workout.objects.filter(user=user)
        total_workouts = user_workouts.count()
        total_calories = user_workouts.aggregate(Sum('calories_burned'))['calories_burned__sum'] or 0
        total_minutes = user_workouts.aggregate(Sum('duration_minutes'))['duration_minutes__sum'] or 0
        
        # Calculate streak
        current_streak = self.calculate_current_streak(user)
        longest_streak = self.calculate_longest_streak(user)
        
        # Get last workout date
        last_workout = user_workouts.order_by('-workout_date').first()
        last_workout_date = last_workout.workout_date if last_workout else None
        
        # Calculate points (calories + minutes + streak bonus)
        points = total_calories + (total_minutes * 2) + (current_streak * 50)
        
        # Update or create leaderboard entry
        leaderboard, created = Leaderboard.objects.get_or_create(
            user=user,
            team=None,  # Global leaderboard
            defaults={
                'total_workouts': total_workouts,
                'total_calories': total_calories,
                'total_minutes': total_minutes,
                'current_streak': current_streak,
                'longest_streak': longest_streak,
                'last_workout_date': last_workout_date,
                'points': points,
            }
        )
        
        if not created:
            leaderboard.total_workouts = total_workouts
            leaderboard.total_calories = total_calories
            leaderboard.total_minutes = total_minutes
            leaderboard.current_streak = current_streak
            leaderboard.longest_streak = longest_streak
            leaderboard.last_workout_date = last_workout_date
            leaderboard.points = points
            leaderboard.save()

    def calculate_current_streak(self, user):
        """Calculate current workout streak for user"""
        workouts = Workout.objects.filter(user=user).order_by('-workout_date')
        if not workouts:
            return 0
        
        streak = 0
        current_date = timezone.now().date()
        
        for workout in workouts:
            if workout.workout_date == current_date or workout.workout_date == current_date - timedelta(days=1):
                streak += 1
                current_date = workout.workout_date - timedelta(days=1)
            else:
                break
        
        return streak

    def calculate_longest_streak(self, user):
        """Calculate longest workout streak for user"""
        workouts = Workout.objects.filter(user=user).order_by('workout_date')
        if not workouts:
            return 0
        
        max_streak = 0
        current_streak = 1
        prev_date = workouts[0].workout_date
        
        for workout in workouts[1:]:
            if workout.workout_date == prev_date + timedelta(days=1):
                current_streak += 1
            else:
                max_streak = max(max_streak, current_streak)
                current_streak = 1
            prev_date = workout.workout_date
        
        return max(max_streak, current_streak)


class LeaderboardViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for Leaderboard operations"""
    queryset = Leaderboard.objects.all()
    serializer_class = LeaderboardSerializer

    def get_queryset(self):
        """Filter leaderboard by team if specified"""
        queryset = super().get_queryset()
        team_id = self.request.query_params.get('team_id')
        
        if team_id:
            queryset = queryset.filter(team_id=team_id)
        else:
            queryset = queryset.filter(team=None)  # Global leaderboard
        
        return queryset.order_by('-points', '-total_calories')


class UserStatsView(APIView):
    """View for user statistics"""
    
    def get(self, request, user_id):
        try:
            user = User.objects.get(id=user_id)
            workouts = Workout.objects.filter(user=user)
            
            # Calculate statistics
            total_workouts = workouts.count()
            total_calories = workouts.aggregate(Sum('calories_burned'))['calories_burned__sum'] or 0
            total_minutes = workouts.aggregate(Sum('duration_minutes'))['duration_minutes__sum'] or 0
            
            # Get leaderboard entry for streaks
            leaderboard = Leaderboard.objects.filter(user=user, team=None).first()
            current_streak = leaderboard.current_streak if leaderboard else 0
            longest_streak = leaderboard.longest_streak if leaderboard else 0
            
            # Favorite activity
            favorite_activity_data = workouts.values('activity__name').annotate(
                count=Count('activity')
            ).order_by('-count').first()
            favorite_activity = favorite_activity_data['activity__name'] if favorite_activity_data else 'None'
            
            # This month statistics
            current_month = timezone.now().replace(day=1)
            this_month_workouts = workouts.filter(workout_date__gte=current_month).count()
            this_month_calories = workouts.filter(workout_date__gte=current_month).aggregate(
                Sum('calories_burned')
            )['calories_burned__sum'] or 0
            
            stats_data = {
                'total_workouts': total_workouts,
                'total_calories': total_calories,
                'total_minutes': total_minutes,
                'current_streak': current_streak,
                'longest_streak': longest_streak,
                'favorite_activity': favorite_activity,
                'this_month_workouts': this_month_workouts,
                'this_month_calories': this_month_calories,
            }
            
            serializer = UserStatsSerializer(stats_data)
            return Response(serializer.data)
            
        except User.DoesNotExist:
            return Response({'error': 'User not found'}, status=status.HTTP_404_NOT_FOUND)


class TeamLeaderboardView(APIView):
    """View for team-specific leaderboard"""
    
    def get(self, request, team_id):
        try:
            team = Team.objects.get(_id=team_id)
            leaderboard = Leaderboard.objects.filter(team=team).order_by('-points', '-total_calories')
            serializer = LeaderboardSerializer(leaderboard, many=True)
            return Response(serializer.data)
        except Team.DoesNotExist:
            return Response({'error': 'Team not found'}, status=status.HTTP_404_NOT_FOUND)


class GlobalLeaderboardView(APIView):
    """View for global leaderboard"""
    
    def get(self, request):
        leaderboard = Leaderboard.objects.filter(team=None).order_by('-points', '-total_calories')[:50]
        serializer = LeaderboardSerializer(leaderboard, many=True)
        return Response(serializer.data)
