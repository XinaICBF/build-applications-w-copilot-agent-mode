from django.db import models
from django.contrib.auth.models import AbstractUser
from djongo import models as djongo_models


class User(AbstractUser):
    """Custom user model for the fitness tracker"""
    email = models.EmailField(unique=True)
    first_name = models.CharField(max_length=30)
    last_name = models.CharField(max_length=30)
    date_of_birth = models.DateField(null=True, blank=True)
    height = models.FloatField(help_text="Height in cm", null=True, blank=True)
    weight = models.FloatField(help_text="Weight in kg", null=True, blank=True)
    fitness_goal = models.CharField(max_length=100, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username', 'first_name', 'last_name']

    class Meta:
        db_table = 'users'

    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.email})"


class Team(djongo_models.Model):
    """Team model for group fitness challenges"""
    _id = djongo_models.ObjectIdField()
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    captain = models.ForeignKey(User, on_delete=models.CASCADE, related_name='captained_teams')
    members = models.ManyToManyField(User, related_name='teams', blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = 'teams'

    def __str__(self):
        return self.name


class Activity(djongo_models.Model):
    """Activity model for tracking different types of exercises"""
    _id = djongo_models.ObjectIdField()
    name = models.CharField(max_length=100)
    category = models.CharField(max_length=50, choices=[
        ('cardio', 'Cardio'),
        ('strength', 'Strength Training'),
        ('flexibility', 'Flexibility'),
        ('sports', 'Sports'),
        ('other', 'Other')
    ])
    description = models.TextField(blank=True)
    calories_per_minute = models.FloatField(help_text="Average calories burned per minute")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'activities'

    def __str__(self):
        return f"{self.name} ({self.category})"


class Workout(djongo_models.Model):
    """Workout model for individual workout sessions"""
    _id = djongo_models.ObjectIdField()
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='workouts')
    activity = models.ForeignKey(Activity, on_delete=models.CASCADE)
    duration_minutes = models.PositiveIntegerField()
    calories_burned = models.PositiveIntegerField()
    notes = models.TextField(blank=True)
    date_logged = models.DateTimeField(auto_now_add=True)
    workout_date = models.DateField()
    intensity = models.CharField(max_length=20, choices=[
        ('low', 'Low'),
        ('moderate', 'Moderate'),
        ('high', 'High'),
        ('very_high', 'Very High')
    ], default='moderate')

    class Meta:
        db_table = 'workouts'
        ordering = ['-workout_date', '-date_logged']

    def __str__(self):
        return f"{self.user.username} - {self.activity.name} on {self.workout_date}"


class Leaderboard(djongo_models.Model):
    """Leaderboard model for tracking user rankings"""
    _id = djongo_models.ObjectIdField()
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    team = models.ForeignKey(Team, on_delete=models.CASCADE, null=True, blank=True)
    total_workouts = models.PositiveIntegerField(default=0)
    total_calories = models.PositiveIntegerField(default=0)
    total_minutes = models.PositiveIntegerField(default=0)
    current_streak = models.PositiveIntegerField(default=0)
    longest_streak = models.PositiveIntegerField(default=0)
    last_workout_date = models.DateField(null=True, blank=True)
    rank_position = models.PositiveIntegerField(default=0)
    points = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'leaderboard'
        ordering = ['-points', '-total_calories']
        unique_together = ['user', 'team']

    def __str__(self):
        team_name = self.team.name if self.team else "Global"
        return f"{self.user.username} - {team_name} Leaderboard"
