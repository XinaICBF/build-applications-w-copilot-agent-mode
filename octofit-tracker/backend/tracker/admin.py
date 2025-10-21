from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, Team, Activity, Workout, Leaderboard


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """Admin configuration for User model"""
    list_display = ['username', 'email', 'first_name', 'last_name', 'is_active', 'date_joined']
    list_filter = ['is_active', 'is_staff', 'date_joined']
    search_fields = ['username', 'email', 'first_name', 'last_name']
    ordering = ['-date_joined']
    
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Fitness Profile', {
            'fields': ('date_of_birth', 'height', 'weight', 'fitness_goal'),
        }),
    )


@admin.register(Team)
class TeamAdmin(admin.ModelAdmin):
    """Admin configuration for Team model"""
    list_display = ['name', 'captain', 'member_count', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['name', 'captain__username', 'captain__email']
    filter_horizontal = ['members']
    ordering = ['-created_at']
    
    def member_count(self, obj):
        return obj.members.count()
    member_count.short_description = 'Members'


@admin.register(Activity)
class ActivityAdmin(admin.ModelAdmin):
    """Admin configuration for Activity model"""
    list_display = ['name', 'category', 'calories_per_minute', 'created_at']
    list_filter = ['category', 'created_at']
    search_fields = ['name', 'description']
    ordering = ['category', 'name']


@admin.register(Workout)
class WorkoutAdmin(admin.ModelAdmin):
    """Admin configuration for Workout model"""
    list_display = ['user', 'activity', 'workout_date', 'duration_minutes', 'calories_burned', 'intensity']
    list_filter = ['intensity', 'workout_date', 'date_logged', 'activity__category']
    search_fields = ['user__username', 'user__email', 'activity__name']
    date_hierarchy = 'workout_date'
    ordering = ['-workout_date', '-date_logged']
    
    fieldsets = (
        ('Workout Details', {
            'fields': ('user', 'activity', 'workout_date', 'intensity'),
        }),
        ('Metrics', {
            'fields': ('duration_minutes', 'calories_burned'),
        }),
        ('Additional Info', {
            'fields': ('notes',),
            'classes': ('collapse',),
        }),
    )


@admin.register(Leaderboard)
class LeaderboardAdmin(admin.ModelAdmin):
    """Admin configuration for Leaderboard model"""
    list_display = ['user', 'team', 'points', 'total_workouts', 'total_calories', 'current_streak', 'rank_position']
    list_filter = ['team', 'updated_at']
    search_fields = ['user__username', 'user__email', 'team__name']
    ordering = ['-points', '-total_calories']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('User & Team', {
            'fields': ('user', 'team'),
        }),
        ('Statistics', {
            'fields': ('total_workouts', 'total_calories', 'total_minutes'),
        }),
        ('Streaks & Ranking', {
            'fields': ('current_streak', 'longest_streak', 'last_workout_date', 'rank_position', 'points'),
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',),
        }),
    )


# Customize admin site header and title
admin.site.site_header = 'OctoFit Tracker Administration'
admin.site.site_title = 'OctoFit Tracker Admin'
admin.site.index_title = 'Welcome to OctoFit Tracker Administration'
