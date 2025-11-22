"""
REST API Serializers for Smart Wardrobe
"""
from rest_framework import serializers
from .models import ClothingItem, Outfit, Feedback, WearEvent, LaundryItem


class ClothingItemSerializer(serializers.ModelSerializer):
    """Serializer for ClothingItem model"""
    
    class Meta:
        model = ClothingItem
        fields = ['id', 'name', 'category', 'photo', 'color', 'brand', 
                  'favorite', 'wear_count', 'in_laundry', 'created_at']
        read_only_fields = ['wear_count', 'created_at']


class OutfitSerializer(serializers.ModelSerializer):
    """Serializer for Outfit model"""
    items = ClothingItemSerializer(many=True, read_only=True)
    item_ids = serializers.PrimaryKeyRelatedField(
        queryset=ClothingItem.objects.all(),
        many=True,
        write_only=True,
        source='items'
    )
    
    class Meta:
        model = Outfit
        fields = ['id', 'name', 'items', 'item_ids', 'photo', 'occasion', 
                  'weather_tag', 'planned_date', 'is_shared', 'share_slug', 'created_at']
        read_only_fields = ['share_slug', 'created_at']


class FeedbackSerializer(serializers.ModelSerializer):
    """Serializer for Feedback model"""
    from_user_name = serializers.CharField(source='from_user.username', read_only=True)
    
    class Meta:
        model = Feedback
        fields = ['id', 'outfit', 'from_user', 'from_user_name', 'comment', 
                  'rating', 'created_at']
        read_only_fields = ['created_at']


class WearEventSerializer(serializers.ModelSerializer):
    """Serializer for WearEvent model"""
    item_name = serializers.CharField(source='item.name', read_only=True)
    
    class Meta:
        model = WearEvent
        fields = ['id', 'item', 'item_name', 'date']


class OutfitRecommendationSerializer(serializers.Serializer):
    """Serializer for AI outfit recommendations"""
    occasion = serializers.ChoiceField(
        choices=['CASUAL', 'WORK', 'FORMAL', 'SPORT', 'PARTY'],
        default='CASUAL'
    )
    weather = serializers.ChoiceField(
        choices=['HOT', 'MILD', 'COLD', 'RAIN'],
        default='MILD'
    )
    location = serializers.CharField(required=False, allow_blank=True)
    use_ai = serializers.BooleanField(default=False)


class StyleAnalysisSerializer(serializers.Serializer):
    """Serializer for wardrobe style analysis"""
    include_suggestions = serializers.BooleanField(default=True)
    analyze_gaps = serializers.BooleanField(default=True)


class LaundryItemSerializer(serializers.ModelSerializer):
    """Serializer for LaundryItem model"""
    item_name = serializers.CharField(source='item.name', read_only=True)
    item_category = serializers.CharField(source='item.category', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    
    class Meta:
        model = LaundryItem
        fields = ['id', 'item', 'item_name', 'item_category', 'status', 'status_display',
                  'added_date', 'wash_date', 'completed_date', 'notes']
        read_only_fields = ['added_date', 'wash_date', 'completed_date']
