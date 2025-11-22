from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('items/add/', views.add_item, name='add_item'),
    path('outfits/', views.outfit_list, name='outfit_list'),
    path('outfits/new/', views.outfit_create, name='outfit_create'),
    path('outfits/<int:pk>/', views.outfit_detail, name='outfit_detail'),
    path('outfits/<int:pk>/regenerate-photo/', views.regenerate_outfit_photo, name='regenerate_outfit_photo'),
    path('calendar/', views.outfit_plan_calendar, name='calendar'),
    path('calendar/<int:year>/<int:month>/', views.outfit_plan_calendar, name='calendar_month'),
    path('recommend/', views.recommend_view, name='recommend'),
    path('recommend/save/', views.save_suggested_outfit, name='save_suggested_outfit'),
    path('outfits/<int:pk>/share/', views.toggle_share_outfit, name='toggle_share_outfit'),
    path('o/<slug:slug>/', views.public_outfit, name='public_outfit'),
    path('feedback/<int:pk>/', views.add_feedback, name='add_feedback'),
    path('wear/log/', views.log_wear, name='log_wear'),
    path('ai/train/', views.train_ai, name='train_ai'),
    path('ai/style-analysis/', views.style_analysis, name='style_analysis'),
    path('laundry/', views.laundry_list, name='laundry_list'),
    path('laundry/add/', views.add_to_laundry, name='add_to_laundry'),
    path('laundry/<int:pk>/update/', views.update_laundry_status, name='update_laundry_status'),
    path('laundry/<int:pk>/remove/', views.remove_from_laundry, name='remove_from_laundry'),
    path('accounts/signup/', views.signup, name='signup'),
]
