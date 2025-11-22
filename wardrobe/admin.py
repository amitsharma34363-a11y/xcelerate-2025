from django.contrib import admin
from .models import ClothingItem, Outfit, WearEvent, Feedback, LaundryItem


@admin.register(ClothingItem)
class ClothingItemAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'favorite', 'wear_count', 'in_laundry', 'user')
    list_filter = ('category', 'favorite', 'in_laundry')


@admin.register(Outfit)
class OutfitAdmin(admin.ModelAdmin):
    list_display = ('name', 'occasion', 'weather_tag', 'planned_date', 'is_shared', 'user')
    list_filter = ('occasion', 'weather_tag', 'is_shared')


@admin.register(WearEvent)
class WearEventAdmin(admin.ModelAdmin):
    list_display = ('item', 'date')


@admin.register(Feedback)
class FeedbackAdmin(admin.ModelAdmin):
    list_display = ('outfit', 'from_user', 'rating', 'created_at')


@admin.register(LaundryItem)
class LaundryItemAdmin(admin.ModelAdmin):
    list_display = ('item', 'status', 'added_date', 'completed_date', 'user')
    list_filter = ('status', 'added_date')
    readonly_fields = ('added_date',)
