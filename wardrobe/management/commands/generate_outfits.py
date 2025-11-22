"""
Management command to generate daily outfit suggestions for all users
Run this command daily (e.g., via cron job or task scheduler)
"""
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta
from wardrobe.models import ClothingItem
from wardrobe.recommender import suggest_outfit, weather_tag_for_location
from wardrobe.ai_service import generate_outfit_description, generate_weekly_outfits


class Command(BaseCommand):
    help = 'Generate daily outfit suggestions for all users'

    def add_arguments(self, parser):
        parser.add_argument(
            '--user',
            type=str,
            help='Generate suggestions for a specific user (username)',
        )
        parser.add_argument(
            '--weekly',
            action='store_true',
            help='Generate weekly outfit plan instead of daily',
        )
        parser.add_argument(
            '--location',
            type=str,
            default='',
            help='Location for weather-based suggestions',
        )

    def handle(self, *args, **options):
        users = User.objects.all()
        
        # Filter to specific user if provided
        if options['user']:
            users = users.filter(username=options['user'])
            if not users.exists():
                self.stdout.write(self.style.ERROR(f"User '{options['user']}' not found"))
                return
        
        location = options.get('location', '')
        is_weekly = options.get('weekly', False)
        
        for user in users:
            # Check if user has any items
            item_count = ClothingItem.objects.filter(user=user).count()
            if item_count == 0:
                self.stdout.write(
                    self.style.WARNING(f"Skipping {user.username}: No items in wardrobe")
                )
                continue
            
            try:
                if is_weekly:
                    self._generate_weekly(user, location)
                else:
                    self._generate_daily(user, location)
            except Exception as e:
                self.stdout.write(
                    self.style.ERROR(f"Error generating for {user.username}: {str(e)}")
                )

    def _generate_daily(self, user, location):
        """Generate daily outfit suggestion"""
        today = timezone.now().date()
        
        # Determine weather
        if location:
            weather = weather_tag_for_location(location)
        else:
            weather = 'MILD'
        
        # Determine occasion based on day of week
        weekday = today.weekday()
        if weekday < 5:  # Monday to Friday
            occasion = 'WORK'
        else:
            occasion = 'CASUAL'
        
        # Get suggestion
        suggestion = suggest_outfit(user, weather=weather, occasion=occasion)
        
        self.stdout.write(
            self.style.SUCCESS(
                f"✓ {user.username}: {suggestion['name']}"
            )
        )
        
        # Print items
        for item in suggestion['items']:
            self.stdout.write(f"  - {item.name} ({item.color} {item.category.lower()})")
        
        # Get AI description if available
        ai_description = generate_outfit_description(
            suggestion['items'],
            occasion,
            weather
        )
        
        if ai_description:
            self.stdout.write(
                self.style.SUCCESS(f"  AI: {ai_description[:100]}...")
            )

    def _generate_weekly(self, user, location):
        """Generate weekly outfit plan"""
        start_date = timezone.now().date()
        
        weekly_plan = generate_weekly_outfits(user, start_date)
        
        if weekly_plan:
            self.stdout.write(
                self.style.SUCCESS(
                    f"✓ Weekly plan for {user.username} starting {start_date}"
                )
            )
            self.stdout.write(weekly_plan['daily_outfits'])
        else:
            self.stdout.write(
                self.style.WARNING(
                    f"AI service not available for {user.username}"
                )
            )
            # Fall back to daily suggestions
            for i in range(7):
                date = start_date + timedelta(days=i)
                self.stdout.write(f"\n{date.strftime('%A, %B %d')}:")
                self._generate_daily(user, location)
