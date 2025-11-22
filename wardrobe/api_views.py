"""
REST API Views for Smart Wardrobe
"""
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.utils import timezone
from datetime import timedelta

from .models import ClothingItem, Outfit, Feedback, WearEvent, LaundryItem
from .serializers import (
    ClothingItemSerializer, OutfitSerializer, FeedbackSerializer,
    WearEventSerializer, OutfitRecommendationSerializer, StyleAnalysisSerializer,
    LaundryItemSerializer
)
from .recommender import suggest_outfit, weather_tag_for_location
from .ai_service import (
    generate_outfit_description, get_style_suggestions,
    generate_weekly_outfits, get_fashion_tips
)
from .outfit_generator import generate_outfit_photo, create_simple_collage
from .color_recognition import get_dominant_color
import os


class ClothingItemViewSet(viewsets.ModelViewSet):
    """
    API endpoint for clothing items
    """
    serializer_class = ClothingItemSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return ClothingItem.objects.filter(user=self.request.user)
    
    def perform_create(self, serializer):
        item = serializer.save(user=self.request.user)
        
        # Auto-detect color if photo is provided
        if item.photo:
            try:
                photo_path = item.photo.path
                if photo_path and os.path.exists(photo_path):
                    detected_color = get_dominant_color(photo_path)
                    item.color = detected_color
                    item.save(update_fields=['color'])
            except Exception as e:
                print(f"Color detection error: {e}")
    
    @action(detail=True, methods=['post'])
    def toggle_favorite(self, request, pk=None):
        """Toggle favorite status of an item"""
        item = self.get_object()
        item.favorite = not item.favorite
        item.save(update_fields=['favorite'])
        return Response({
            'status': 'success',
            'favorite': item.favorite
        })
    
    @action(detail=False, methods=['get'])
    def by_category(self, request):
        """Get items grouped by category"""
        items = self.get_queryset()
        result = {}
        
        for category_code, category_label in ClothingItem.CATEGORY_CHOICES:
            category_items = items.filter(category=category_code)
            result[category_code] = {
                'label': category_label,
                'items': ClothingItemSerializer(category_items, many=True).data
            }
        
        return Response(result)


class OutfitViewSet(viewsets.ModelViewSet):
    """
    API endpoint for outfits
    """
    serializer_class = OutfitSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return Outfit.objects.filter(user=self.request.user).prefetch_related('items')
    
    def perform_create(self, serializer):
        outfit = serializer.save(user=self.request.user)
        
        # Auto-generate outfit photo if not provided
        if not outfit.photo:
            items = list(outfit.items.all())
            if items:
                photo_file = generate_outfit_photo(items, outfit.name)
                if photo_file:
                    outfit.photo.save(photo_file.name, photo_file, save=True)
    
    @action(detail=True, methods=['post'])
    def toggle_share(self, request, pk=None):
        """Toggle sharing status of an outfit"""
        outfit = self.get_object()
        outfit.is_shared = not outfit.is_shared
        outfit.save(update_fields=['is_shared'])
        
        share_url = None
        if outfit.is_shared:
            share_url = f"/share/outfit/{outfit.share_slug}/"
        
        return Response({
            'status': 'success',
            'is_shared': outfit.is_shared,
            'share_url': share_url
        })
    
    @action(detail=True, methods=['post'])
    def add_feedback(self, request, pk=None):
        """Add feedback to an outfit"""
        outfit = self.get_object()
        serializer = FeedbackSerializer(data=request.data)
        
        if serializer.is_valid():
            serializer.save(
                outfit=outfit,
                from_user=request.user
            )
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['post'])
    def regenerate_photo(self, request, pk=None):
        """Regenerate outfit photo from items"""
        outfit = self.get_object()
        
        items = list(outfit.items.all())
        if not items:
            return Response(
                {'error': 'No items in outfit to generate photo'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        photo_file = generate_outfit_photo(items, outfit.name)
        if photo_file:
            # Delete old photo if exists
            if outfit.photo:
                try:
                    if os.path.exists(outfit.photo.path):
                        os.remove(outfit.photo.path)
                except:
                    pass
            
            outfit.photo.save(photo_file.name, photo_file, save=True)
            
            return Response({
                'status': 'success',
                'message': 'Outfit photo regenerated',
                'photo_url': outfit.photo.url if outfit.photo else None
            })
        else:
            return Response(
                {'error': 'Failed to generate outfit photo'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    @action(detail=True, methods=['get'])
    def ai_description(self, request, pk=None):
        """Get AI-generated description of the outfit"""
        outfit = self.get_object()
        items = list(outfit.items.all())
        
        description = generate_outfit_description(
            items,
            outfit.occasion,
            outfit.weather_tag
        )
        
        if description:
            return Response({
                'outfit_id': outfit.id,
                'description': description
            })
        else:
            return Response({
                'error': 'AI service not available. Please configure OPENAI_API_KEY.'
            }, status=status.HTTP_503_SERVICE_UNAVAILABLE)
    
    @action(detail=False, methods=['get'])
    def calendar(self, request):
        """Get outfits planned for a specific month"""
        year = request.query_params.get('year', timezone.now().year)
        month = request.query_params.get('month', timezone.now().month)
        
        outfits = self.get_queryset().filter(
            planned_date__year=year,
            planned_date__month=month
        ).order_by('planned_date')
        
        serializer = self.get_serializer(outfits, many=True)
        return Response(serializer.data)


class RecommendationViewSet(viewsets.ViewSet):
    """
    API endpoint for AI-powered recommendations
    """
    permission_classes = [IsAuthenticated]
    
    @action(detail=False, methods=['post'])
    def suggest_outfit(self, request):
        """Get outfit recommendation based on weather and occasion"""
        serializer = OutfitRecommendationSerializer(data=request.data)
        
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        data = serializer.validated_data
        occasion = data['occasion']
        location = data.get('location')
        use_ai = data.get('use_ai', False)
        
        # Get weather
        if location:
            weather = weather_tag_for_location(location)
        else:
            weather = data['weather']
        
        # Get outfit suggestion
        suggestion = suggest_outfit(request.user, weather=weather, occasion=occasion)
        
        response_data = {
            'occasion': occasion,
            'weather': weather,
            'items': ClothingItemSerializer(suggestion['items'], many=True).data,
            'name': suggestion['name']
        }
        
        # Add AI description if requested
        if use_ai and suggestion['items']:
            description = generate_outfit_description(
                suggestion['items'],
                occasion,
                weather
            )
            if description:
                response_data['ai_description'] = description
        
        return Response(response_data)
    
    @action(detail=False, methods=['get'])
    def style_analysis(self, request):
        """Get AI-powered wardrobe analysis and suggestions"""
        serializer = StyleAnalysisSerializer(data=request.query_params)
        
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        items = ClothingItem.objects.filter(user=request.user)
        
        if items.count() == 0:
            return Response({
                'error': 'No items in wardrobe. Add some items first.'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Get AI suggestions
        suggestions = get_style_suggestions(items)
        
        if suggestions:
            return Response(suggestions)
        else:
            return Response({
                'error': 'AI service not available. Please configure OPENAI_API_KEY.',
                'wardrobe_stats': {
                    'total_items': items.count()
                }
            }, status=status.HTTP_503_SERVICE_UNAVAILABLE)
    
    @action(detail=False, methods=['post'])
    def weekly_plan(self, request):
        """Generate a week's worth of outfit suggestions"""
        start_date = request.data.get('start_date', timezone.now().date())
        
        if isinstance(start_date, str):
            from datetime import datetime
            start_date = datetime.strptime(start_date, '%Y-%m-%d').date()
        
        weekly_plan = generate_weekly_outfits(request.user, start_date)
        
        if weekly_plan:
            return Response(weekly_plan)
        else:
            return Response({
                'error': 'AI service not available. Please configure OPENAI_API_KEY.'
            }, status=status.HTTP_503_SERVICE_UNAVAILABLE)
    
    @action(detail=False, methods=['get'])
    def fashion_tips(self, request):
        """Get fashion tips for a specific occasion"""
        occasion = request.query_params.get('occasion', 'CASUAL')
        season = request.query_params.get('season')
        
        tips = get_fashion_tips(occasion, season)
        
        if tips:
            return Response({
                'occasion': occasion,
                'season': season,
                'tips': tips
            })
        else:
            return Response({
                'error': 'AI service not available. Please configure OPENAI_API_KEY.'
            }, status=status.HTTP_503_SERVICE_UNAVAILABLE)


class WearEventViewSet(viewsets.ModelViewSet):
    """
    API endpoint for wear events (tracking when items are worn)
    """
    serializer_class = WearEventSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        user_items = ClothingItem.objects.filter(user=self.request.user)
        return WearEvent.objects.filter(item__in=user_items)
    
    @action(detail=False, methods=['get'])
    def stats(self, request):
        """Get wear statistics"""
        items = ClothingItem.objects.filter(user=request.user)
        
        most_worn = items.order_by('-wear_count')[:5]
        least_worn = items.order_by('wear_count')[:5]
        
        return Response({
            'most_worn': ClothingItemSerializer(most_worn, many=True).data,
            'least_worn': ClothingItemSerializer(least_worn, many=True).data,
            'total_items': items.count(),
            'average_wear_count': sum(item.wear_count for item in items) / max(items.count(), 1)
        })


class LaundryViewSet(viewsets.ModelViewSet):
    """
    API endpoint for laundry tracking
    """
    serializer_class = LaundryItemSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return LaundryItem.objects.filter(user=self.request.user).select_related('item')
    
    def perform_create(self, serializer):
        laundry_item = serializer.save(user=self.request.user)
        # Mark item as in laundry
        item = laundry_item.item
        item.in_laundry = True
        item.save(update_fields=['in_laundry'])
    
    @action(detail=True, methods=['post'])
    def update_status(self, request, pk=None):
        """Update laundry item status"""
        laundry_item = self.get_object()
        new_status = request.data.get('status')
        
        if new_status not in dict(LaundryItem.STATUS_CHOICES):
            return Response(
                {'error': 'Invalid status'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        laundry_item.status = new_status
        
        # Set timestamps
        if new_status == 'WASHING' and not laundry_item.wash_date:
            laundry_item.wash_date = timezone.now()
        elif new_status == 'COMPLETE':
            laundry_item.completed_date = timezone.now()
            # Mark item as clean and available
            item = laundry_item.item
            item.in_laundry = False
            item.save(update_fields=['in_laundry'])
        
        laundry_item.save()
        
        return Response({
            'status': 'success',
            'new_status': new_status,
            'data': LaundryItemSerializer(laundry_item).data
        })
    
    @action(detail=False, methods=['get'])
    def by_status(self, request):
        """Get laundry items grouped by status"""
        laundry_items = self.get_queryset()
        
        result = {}
        for status_code, status_label in LaundryItem.STATUS_CHOICES:
            items = laundry_items.filter(status=status_code)
            result[status_code] = {
                'label': status_label,
                'count': items.count(),
                'items': LaundryItemSerializer(items, many=True).data
            }
        
        return Response(result)
    
    def perform_destroy(self, instance):
        # Mark item as not in laundry when removed
        item = instance.item
        item.in_laundry = False
        item.save(update_fields=['in_laundry'])
        instance.delete()
