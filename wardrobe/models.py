from django.db import models
from django.contrib.auth.models import User
import uuid


class ClothingItem(models.Model):
    CATEGORY_CHOICES = [
        ('SHIRT', 'Topwear'),
        ('PANTS', 'Bottomwear'),
        ('SHOES', 'Shoes'),
        ('ACCESSORY', 'Accessories'),
        ('INNERWEAR', 'Innerwear'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='items')
    name = models.CharField(max_length=120)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    photo = models.ImageField(upload_to='items/')
    color = models.CharField(max_length=50, blank=True)
    brand = models.CharField(max_length=80, blank=True)
    favorite = models.BooleanField(default=False)
    wear_count = models.PositiveIntegerField(default=0)
    in_laundry = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.name} ({self.category})'


class Outfit(models.Model):
    OCCASION_CHOICES = [
        ('CASUAL', 'Casual'),
        ('WORK', 'Work'),
        ('FORMAL', 'Formal'),
        ('SPORT', 'Sport'),
        ('PARTY', 'Party'),
    ]

    WEATHER_CHOICES = [
        ('HOT', 'Hot'),
        ('MILD', 'Mild'),
        ('COLD', 'Cold'),
        ('RAIN', 'Rainy'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='outfits')
    name = models.CharField(max_length=120)
    items = models.ManyToManyField(ClothingItem, related_name='outfits')
    photo = models.ImageField(upload_to='outfits/', blank=True, null=True)
    occasion = models.CharField(max_length=20, choices=OCCASION_CHOICES, default='CASUAL')
    weather_tag = models.CharField(max_length=10, choices=WEATHER_CHOICES, default='MILD')
    planned_date = models.DateField(blank=True, null=True)
    is_shared = models.BooleanField(default=False)
    share_slug = models.SlugField(max_length=36, unique=True, default=uuid.uuid4, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class WearEvent(models.Model):
    item = models.ForeignKey(ClothingItem, on_delete=models.CASCADE, related_name='wear_events')
    date = models.DateField()

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        ClothingItem.objects.filter(pk=self.item_id).update(wear_count=models.F('wear_count') + 1)

    def __str__(self):
        return f'{self.item.name} worn on {self.date}'


class Feedback(models.Model):
    outfit = models.ForeignKey(Outfit, on_delete=models.CASCADE, related_name='feedbacks')
    from_user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='given_feedbacks')
    comment = models.TextField()
    rating = models.PositiveSmallIntegerField(default=5)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'Feedback by {self.from_user.username}'


class LaundryItem(models.Model):
    STATUS_CHOICES = [
        ('PENDING', 'Pending Wash'),
        ('WASHING', 'In Washing Machine'),
        ('DRYING', 'Drying'),
        ('IRONING', 'Ready to Iron'),
        ('COMPLETE', 'Clean & Ready'),
    ]

    item = models.ForeignKey(ClothingItem, on_delete=models.CASCADE, related_name='laundry_history')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='laundry_items')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    added_date = models.DateTimeField(auto_now_add=True)
    wash_date = models.DateTimeField(null=True, blank=True)
    completed_date = models.DateTimeField(null=True, blank=True)
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ['-added_date']

    def __str__(self):
        return f'{self.item.name} - {self.status}'
