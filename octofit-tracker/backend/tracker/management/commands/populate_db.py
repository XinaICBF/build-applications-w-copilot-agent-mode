from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import date, timedelta
import random
from tracker.models import User, Team, Activity, Workout, Leaderboard


class Command(BaseCommand):
    help = 'Populate the database with test data for OctoFit Tracker'

    def add_arguments(self, parser):
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Clear existing data before populating',
        )

    def handle(self, *args, **options):
        if options['clear']:
            self.stdout.write(self.style.WARNING('Clearing existing data...'))
            Leaderboard.objects.all().delete()
            Workout.objects.all().delete()
            Team.objects.all().delete()
            Activity.objects.all().delete()
            User.objects.filter(is_superuser=False).delete()
            self.stdout.write(self.style.SUCCESS('Existing data cleared.'))

        self.stdout.write('Populating database with test data...')

        # Create activities
        activities_data = [
            {'name': 'Running', 'category': 'cardio', 'calories_per_minute': 10.0, 'description': 'Outdoor or treadmill running'},
            {'name': 'Cycling', 'category': 'cardio', 'calories_per_minute': 8.0, 'description': 'Road or stationary bike cycling'},
            {'name': 'Swimming', 'category': 'cardio', 'calories_per_minute': 12.0, 'description': 'Pool or open water swimming'},
            {'name': 'Weight Lifting', 'category': 'strength', 'calories_per_minute': 6.0, 'description': 'Free weights and machines'},
            {'name': 'Push-ups', 'category': 'strength', 'calories_per_minute': 7.0, 'description': 'Bodyweight push-ups'},
            {'name': 'Yoga', 'category': 'flexibility', 'calories_per_minute': 3.0, 'description': 'Various yoga poses and flows'},
            {'name': 'Pilates', 'category': 'flexibility', 'calories_per_minute': 4.0, 'description': 'Core strengthening exercises'},
            {'name': 'Basketball', 'category': 'sports', 'calories_per_minute': 9.0, 'description': 'Full court or half court games'},
            {'name': 'Tennis', 'category': 'sports', 'calories_per_minute': 8.0, 'description': 'Singles or doubles tennis'},
            {'name': 'Walking', 'category': 'cardio', 'calories_per_minute': 4.0, 'description': 'Brisk walking outdoors or indoors'},
        ]

        activities = []
        for activity_data in activities_data:
            activity, created = Activity.objects.get_or_create(
                name=activity_data['name'],
                defaults=activity_data
            )
            activities.append(activity)
            if created:
                self.stdout.write(f'Created activity: {activity.name}')

        # Create users
        users_data = [
            {'username': 'alice_runner', 'email': 'alice@example.com', 'first_name': 'Alice', 'last_name': 'Johnson', 'fitness_goal': 'Marathon training'},
            {'username': 'bob_lifter', 'email': 'bob@example.com', 'first_name': 'Bob', 'last_name': 'Smith', 'fitness_goal': 'Build muscle mass'},
            {'username': 'carol_swimmer', 'email': 'carol@example.com', 'first_name': 'Carol', 'last_name': 'Davis', 'fitness_goal': 'Improve endurance'},
            {'username': 'david_cyclist', 'email': 'david@example.com', 'first_name': 'David', 'last_name': 'Wilson', 'fitness_goal': 'Lose weight'},
            {'username': 'emma_yogi', 'email': 'emma@example.com', 'first_name': 'Emma', 'last_name': 'Brown', 'fitness_goal': 'Flexibility and balance'},
            {'username': 'frank_athlete', 'email': 'frank@example.com', 'first_name': 'Frank', 'last_name': 'Miller', 'fitness_goal': 'General fitness'},
            {'username': 'grace_walker', 'email': 'grace@example.com', 'first_name': 'Grace', 'last_name': 'Taylor', 'fitness_goal': 'Daily activity'},
            {'username': 'henry_boxer', 'email': 'henry@example.com', 'first_name': 'Henry', 'last_name': 'Anderson', 'fitness_goal': 'Combat training'},
        ]

        users = []
        for user_data in users_data:
            user, created = User.objects.get_or_create(
                username=user_data['username'],
                defaults={
                    **user_data,
                    'height': random.uniform(160, 190),
                    'weight': random.uniform(55, 95),
                    'date_of_birth': date(1990, 1, 1) + timedelta(days=random.randint(0, 10000)),
                }
            )
            if created:
                user.set_password('testpass123')
                user.save()
            users.append(user)
            if created:
                self.stdout.write(f'Created user: {user.username}')

        # Create teams
        teams_data = [
            {'name': 'Morning Warriors', 'description': 'Early morning workout enthusiasts', 'captain': users[0]},
            {'name': 'Strength Squad', 'description': 'Focused on strength training', 'captain': users[1]},
            {'name': 'Cardio Kings', 'description': 'Cardiovascular fitness champions', 'captain': users[2]},
            {'name': 'Flexibility First', 'description': 'Yoga and stretching focused team', 'captain': users[4]},
        ]

        teams = []
        for team_data in teams_data:
            team, created = Team.objects.get_or_create(
                name=team_data['name'],
                defaults=team_data
            )
            teams.append(team)
            if created:
                # Add random members to teams
                team_members = random.sample(users, random.randint(2, 4))
                for member in team_members:
                    team.members.add(member)
                self.stdout.write(f'Created team: {team.name} with {len(team_members)} members')

        # Create workouts for the past 30 days
        self.stdout.write('Creating workout data...')
        workout_count = 0
        
        for user in users:
            # Each user has workouts over the past 30 days
            num_workouts = random.randint(10, 25)
            
            for _ in range(num_workouts):
                workout_date = date.today() - timedelta(days=random.randint(0, 30))
                activity = random.choice(activities)
                duration = random.randint(15, 120)  # 15 minutes to 2 hours
                calories = int(duration * activity.calories_per_minute * random.uniform(0.8, 1.2))
                intensity = random.choice(['low', 'moderate', 'high', 'very_high'])
                
                workout, created = Workout.objects.get_or_create(
                    user=user,
                    activity=activity,
                    workout_date=workout_date,
                    defaults={
                        'duration_minutes': duration,
                        'calories_burned': calories,
                        'intensity': intensity,
                        'notes': f'Great {intensity} intensity {activity.name} session!',
                    }
                )
                
                if created:
                    workout_count += 1

        self.stdout.write(f'Created {workout_count} workout records')

        # Create leaderboard entries
        self.stdout.write('Updating leaderboard...')
        
        for user in users:
            user_workouts = Workout.objects.filter(user=user)
            total_workouts = user_workouts.count()
            total_calories = sum(w.calories_burned for w in user_workouts)
            total_minutes = sum(w.duration_minutes for w in user_workouts)
            
            # Calculate streaks (simplified)
            current_streak = random.randint(0, 7)
            longest_streak = random.randint(current_streak, 15)
            
            # Calculate points
            points = total_calories + (total_minutes * 2) + (current_streak * 50)
            
            # Get last workout date
            last_workout = user_workouts.order_by('-workout_date').first()
            last_workout_date = last_workout.workout_date if last_workout else None
            
            # Create global leaderboard entry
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
            
            if created:
                self.stdout.write(f'Created leaderboard entry for {user.username}: {points} points')

        # Update rank positions
        global_leaderboard = Leaderboard.objects.filter(team=None).order_by('-points', '-total_calories')
        for rank, entry in enumerate(global_leaderboard, 1):
            entry.rank_position = rank
            entry.save()

        self.stdout.write(
            self.style.SUCCESS(
                f'Successfully populated database with:\n'
                f'- {len(activities)} activities\n'
                f'- {len(users)} users\n'
                f'- {len(teams)} teams\n'
                f'- {workout_count} workouts\n'
                f'- {len(users)} leaderboard entries'
            )
        )