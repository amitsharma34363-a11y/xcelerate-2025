"""
REST API URL Configuration
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .api_views import (
    ClothingItemViewSet, OutfitViewSet, 
    RecommendationViewSet, WearEventViewSet, LaundryViewSet
)

# Create router and register viewsets
router = DefaultRouter()
router.register(r'items', ClothingItemViewSet, basename='api-items')
router.register(r'outfits', OutfitViewSet, basename='api-outfits')
router.register(r'recommendations', RecommendationViewSet, basename='api-recommendations')
router.register(r'wear-events', WearEventViewSet, basename='api-wear-events')
router.register(r'laundry', LaundryViewSet, basename='api-laundry')

urlpatterns = [
    path('', include(router.urls)),
]
