from rest_framework import serializers
from .models import User, Team, Activity, Workout, Leaderboard


class UserSerializer(serializers.ModelSerializer):
    """Serializer for User model"""
    id = serializers.CharField(read_only=True)
    
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name', 
                 'date_of_birth', 'height', 'weight', 'fitness_goal', 
                 'created_at', 'updated_at']
        extra_kwargs = {
            'password': {'write_only': True}
        }

    def to_representation(self, instance):
        """Convert ObjectId to string"""
        data = super().to_representation(instance)
        if hasattr(instance, '_id'):
            data['id'] = str(instance._id) if instance._id else str(instance.id)
        return data


class TeamSerializer(serializers.ModelSerializer):
    """Serializer for Team model"""
    id = serializers.CharField(read_only=True, source='_id')
    captain_name = serializers.CharField(source='captain.get_full_name', read_only=True)
    member_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Team
        fields = ['id', 'name', 'description', 'captain', 'captain_name', 
                 'members', 'member_count', 'created_at', 'updated_at', 'is_active']

    def get_member_count(self, obj):
        """Get the number of team members"""
        return obj.members.count()

    def to_representation(self, instance):
        """Convert ObjectId to string"""
        data = super().to_representation(instance)
        if hasattr(instance, '_id') and instance._id:
            data['id'] = str(instance._id)
        return data


class ActivitySerializer(serializers.ModelSerializer):
    """Serializer for Activity model"""
    id = serializers.CharField(read_only=True, source='_id')
    
    class Meta:
        model = Activity
        fields = ['id', 'name', 'category', 'description', 'calories_per_minute', 'created_at']

    def to_representation(self, instance):
        """Convert ObjectId to string"""
        data = super().to_representation(instance)
        if hasattr(instance, '_id') and instance._id:
            data['id'] = str(instance._id)
        return data


class WorkoutSerializer(serializers.ModelSerializer):
    """Serializer for Workout model"""
    id = serializers.CharField(read_only=True, source='_id')
    user_name = serializers.CharField(source='user.get_full_name', read_only=True)
    activity_name = serializers.CharField(source='activity.name', read_only=True)
    
    class Meta:
        model = Workout
        fields = ['id', 'user', 'user_name', 'activity', 'activity_name', 
                 'duration_minutes', 'calories_burned', 'notes', 'date_logged', 
                 'workout_date', 'intensity']

    def to_representation(self, instance):
        """Convert ObjectId to string"""
        data = super().to_representation(instance)
        if hasattr(instance, '_id') and instance._id:
            data['id'] = str(instance._id)
        return data


class WorkoutCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating workout entries"""
    
    class Meta:
        model = Workout
        fields = ['user', 'activity', 'duration_minutes', 'calories_burned', 
                 'notes', 'workout_date', 'intensity']


class LeaderboardSerializer(serializers.ModelSerializer):
    """Serializer for Leaderboard model"""
    id = serializers.CharField(read_only=True, source='_id')
    user_name = serializers.CharField(source='user.get_full_name', read_only=True)
    user_email = serializers.CharField(source='user.email', read_only=True)
    team_name = serializers.CharField(source='team.name', read_only=True)
    
    class Meta:
        model = Leaderboard
        fields = ['id', 'user', 'user_name', 'user_email', 'team', 'team_name',
                 'total_workouts', 'total_calories', 'total_minutes', 
                 'current_streak', 'longest_streak', 'last_workout_date',
                 'rank_position', 'points', 'created_at', 'updated_at']

    def to_representation(self, instance):
        """Convert ObjectId to string"""
        data = super().to_representation(instance)
        if hasattr(instance, '_id') and instance._id:
            data['id'] = str(instance._id)
        return data


class UserStatsSerializer(serializers.Serializer):
    """Serializer for user statistics"""
    total_workouts = serializers.IntegerField()
    total_calories = serializers.IntegerField()
    total_minutes = serializers.IntegerField()
    current_streak = serializers.IntegerField()
    longest_streak = serializers.IntegerField()
    favorite_activity = serializers.CharField()
    this_month_workouts = serializers.IntegerField()
    this_month_calories = serializers.IntegerField()