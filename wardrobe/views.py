from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.utils import timezone
from calendar import monthrange
from datetime import date

from .models import ClothingItem, Outfit, Feedback, WearEvent, LaundryItem
from .forms import ClothingItemForm, OutfitForm, FeedbackForm, WearEventForm, LaundryItemForm
from .recommender import suggest_outfit, weather_tag_for_location, train_style_model
from .color_recognition import get_dominant_color
from .ai_service import generate_outfit_description, get_style_suggestions, get_fashion_tips
from .outfit_generator import generate_outfit_photo, create_simple_collage
import os


def home(request):
    """Landing page for non-authenticated users, dashboard for authenticated users"""
    if request.user.is_authenticated:
        return redirect('dashboard')
    return render(request, 'wardrobe/landing.html')


@login_required
def dashboard(request):
    items = ClothingItem.objects.filter(user=request.user).order_by('-favorite', '-created_at')
    categories = {}
    category_list = []
    for c, label in ClothingItem.CATEGORY_CHOICES:
        category_items = items.filter(category=c)
        categories[c] = category_items
        category_list.append({'key': c, 'label': label, 'items': category_items})
    return render(request, 'wardrobe/item_list.html', {
        'categories': categories,
        'category_list': category_list
    })


@login_required
def add_item(request):
    if request.method == 'POST':
        form = ClothingItemForm(request.POST, request.FILES)
        if form.is_valid():
            item = form.save(commit=False)
            item.user = request.user
            
            # Save first to get the photo path
            item.save()
            
            # Auto-detect color using AI if photo is provided
            if item.photo:
                try:
                    photo_path = item.photo.path
                    if photo_path and os.path.exists(photo_path):
                        detected_color = get_dominant_color(photo_path)
                        item.color = detected_color
                        item.save(update_fields=['color'])
                        messages.success(request, f'Item added! Color detected: {detected_color}')
                    else:
                        messages.success(request, 'Item added!')
                except Exception as e:
                    # If color detection fails, still save the item
                    print(f"Color detection error: {e}")
                    messages.success(request, 'Item added!')
            else:
                messages.success(request, 'Item added!')
            
            return redirect('dashboard')
    else:
        form = ClothingItemForm()
    return render(request, 'wardrobe/item_form.html', {'form': form, 'title': 'Add Item'})


@login_required
def outfit_list(request):
    """List all saved outfits"""
    outfits = Outfit.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'wardrobe/outfit_list.html', {'outfits': outfits})


@login_required
def outfit_create(request):
    if request.method == 'POST':
        form = OutfitForm(request.POST, request.FILES)
        if form.is_valid():
            outfit = form.save(commit=False)
            outfit.user = request.user
            outfit.save()
            form.save_m2m()
            
            # Auto-generate outfit photo if not provided
            if not outfit.photo:
                items = list(outfit.items.all())
                if items:
                    photo_file = generate_outfit_photo(items, outfit.name)
                    if photo_file:
                        outfit.photo.save(photo_file.name, photo_file, save=True)
                        messages.success(request, 'Outfit created with auto-generated photo!')
                    else:
                        messages.success(request, 'Outfit created!')
                else:
                    messages.success(request, 'Outfit created!')
            else:
                messages.success(request, 'Outfit created!')
            
            return redirect('outfit_detail', pk=outfit.pk)
    else:
        form = OutfitForm()
    return render(request, 'wardrobe/item_form.html', {'form': form, 'title': 'Create Outfit'})


@login_required
def outfit_detail(request, pk):
    outfit = get_object_or_404(Outfit, pk=pk, user=request.user)
    feedback_form = FeedbackForm()
    return render(request, 'wardrobe/outfit_detail.html', {'outfit': outfit, 'feedback_form': feedback_form})


@login_required
def outfit_plan_calendar(request, year=None, month=None):
    today = timezone.localdate()
    year = int(year or today.year)
    month = int(month or today.month)
    first_weekday, days_in_month = monthrange(year, month)
    days = []
    for d in range(1, days_in_month + 1):
        ddate = date(year, month, d)
        outfits = Outfit.objects.filter(user=request.user, planned_date=ddate)
        days.append({'date': ddate, 'outfits': outfits})
    return render(request, 'wardrobe/outfit_calendar.html', {'days': days, 'year': year, 'month': month})


@login_required
def recommend_view(request):
    occasion = request.GET.get('occasion', 'CASUAL').upper()
    location = request.GET.get('location', '').strip()
    weather_param = request.GET.get('weather')
    use_ai = request.GET.get('use_ai', 'false').lower() == 'true'
    
    # Handle location - ignore if it's "None" string or empty
    if location and location.lower() != 'none' and location:
        weather = weather_tag_for_location(location)
    else:
        weather = (weather_param or 'MILD').upper()
    
    suggestion = suggest_outfit(request.user, weather=weather, occasion=occasion)
    
    # Get AI description if requested
    ai_description = None
    if use_ai and suggestion.get('items'):
        ai_description = generate_outfit_description(
            suggestion['items'],
            occasion,
            weather
        )
    
    # Get fashion tips
    fashion_tips = None
    if use_ai:
        from datetime import datetime
        month = datetime.now().month
        if month in [12, 1, 2]:
            season = 'Winter'
        elif month in [3, 4, 5]:
            season = 'Spring'
        elif month in [6, 7, 8]:
            season = 'Summer'
        else:
            season = 'Fall'
        
        tips_text = get_fashion_tips(occasion, season)
        # Convert tips text to list if it's a string
        if tips_text:
            # Split by newlines or numbers to create a list
            import re
            tips_list = re.split(r'\n\d+\.|\n-|\n•', tips_text)
            fashion_tips = [tip.strip() for tip in tips_list if tip.strip()]
            if not fashion_tips:
                # If splitting didn't work, just use the whole text as one tip
                fashion_tips = [tips_text]
    
    return render(request, 'wardrobe/outfit_detail.html', {
        'suggestion': suggestion,
        'outfit': None,
        'location': location,
        'ai_description': ai_description,
        'fashion_tips': fashion_tips,
        'use_ai': use_ai,
        'occasion': occasion,
        'weather': weather
    })


@login_required
def save_suggested_outfit(request):
    """Save an AI-suggested outfit to the user's outfits"""
    if request.method == 'POST':
        item_ids = request.POST.getlist('items')
        occasion = request.POST.get('occasion', 'CASUAL')
        weather = request.POST.get('weather', 'MILD')
        outfit_name = request.POST.get('name', '').strip()
        
        if not item_ids:
            messages.error(request, 'No items selected to save.')
            return redirect('recommend')
        
        # Get the items
        items = ClothingItem.objects.filter(id__in=item_ids, user=request.user)
        if not items.exists():
            messages.error(request, 'Invalid items selected.')
            return redirect('recommend')
        
        # Create outfit name if not provided
        if not outfit_name:
            occasion_display = dict(Outfit.OCCASION_CHOICES).get(occasion, occasion)
            weather_display = dict(Outfit.WEATHER_CHOICES).get(weather, weather)
            outfit_name = f"{occasion_display} Outfit - {weather_display}"
        
        # Create the outfit
        outfit = Outfit.objects.create(
            user=request.user,
            name=outfit_name,
            occasion=occasion,
            weather_tag=weather
        )
        
        # Add items to outfit
        outfit.items.set(items)
        
        # Try to generate outfit photo
        try:
            from .outfit_generator import generate_outfit_photo
            items_list = list(items)
            if items_list:
                photo_file = generate_outfit_photo(items_list, outfit.name)
                if photo_file:
                    outfit.photo.save(photo_file.name, photo_file, save=True)
        except Exception as e:
            print(f"Could not generate outfit photo: {e}")
        
        messages.success(request, f'Outfit "{outfit.name}" saved successfully!')
        return redirect('outfit_detail', pk=outfit.pk)
    
    return redirect('recommend')


@login_required
def toggle_share_outfit(request, pk):
    outfit = get_object_or_404(Outfit, pk=pk, user=request.user)
    outfit.is_shared = not outfit.is_shared
    outfit.save(update_fields=['is_shared'])
    messages.info(request, 'Sharing toggled.')
    return redirect('outfit_detail', pk=pk)


def public_outfit(request, slug):
    outfit = get_object_or_404(Outfit, share_slug=slug, is_shared=True)
    return render(request, 'wardrobe/outfit_detail.html', {'outfit': outfit, 'public': True})


@login_required
def add_feedback(request, pk):
    outfit = get_object_or_404(Outfit, pk=pk, user=request.user)
    if request.method == 'POST':
        form = FeedbackForm(request.POST)
        if form.is_valid():
            fb = form.save(commit=False)
            fb.outfit = outfit
            fb.from_user = request.user
            fb.save()
            messages.success(request, 'Feedback posted.')
    return redirect('outfit_detail', pk=pk)


@login_required
def log_wear(request):
    if request.method == 'POST':
        form = WearEventForm(request.POST)
        if form.is_valid():
            we = form.save()
            messages.success(request, f'Logged wear: {we.item.name} on {we.date}')
            return redirect('dashboard')
    else:
        form = WearEventForm()
    return render(request, 'wardrobe/item_form.html', {'form': form, 'title': 'Log Wear'})

@login_required
def train_ai(request):
    ok = train_style_model(request.user)
    if ok:
        messages.success(request, 'AI model trained from your outfits and feedback.')
    else:
        messages.info(request, 'Not enough labeled data; a baseline model was created.')
    return redirect('recommend')

def signup(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Account created and logged in!')
            return redirect('dashboard')
    else:
        form = UserCreationForm()
    return render(request, 'signup.html', {'form': form})


@login_required
def style_analysis(request):
    """AI-powered wardrobe analysis and suggestions"""
    items = ClothingItem.objects.filter(user=request.user)
    
    if items.count() == 0:
        messages.warning(request, 'Add some items to your wardrobe first to get AI analysis.')
        return redirect('dashboard')
    
    # Get AI suggestions
    suggestions = get_style_suggestions(items)
    
    if not suggestions:
        messages.warning(request, 'AI service not available. Please configure OPENAI_API_KEY in your .env file.')
        return redirect('dashboard')
    
    return render(request, 'wardrobe/style_analysis.html', {
        'suggestions': suggestions,
        'item_count': items.count()
    })


@login_required
def laundry_list(request):
    """View all laundry items"""
    laundry_items = LaundryItem.objects.filter(user=request.user).select_related('item')
    
    # Group by status
    pending = laundry_items.filter(status='PENDING')
    washing = laundry_items.filter(status='WASHING')
    drying = laundry_items.filter(status='DRYING')
    ironing = laundry_items.filter(status='IRONING')
    complete = laundry_items.filter(status='COMPLETE')[:10]  # Show last 10 completed
    
    return render(request, 'wardrobe/laundry_list.html', {
        'pending': pending,
        'washing': washing,
        'drying': drying,
        'ironing': ironing,
        'complete': complete,
    })


@login_required
def add_to_laundry(request):
    """Add item to laundry"""
    if request.method == 'POST':
        form = LaundryItemForm(request.POST)
        if form.is_valid():
            laundry_item = form.save(commit=False)
            laundry_item.user = request.user
            laundry_item.save()
            
            # Mark item as in laundry
            item = laundry_item.item
            item.in_laundry = True
            item.save(update_fields=['in_laundry'])
            
            messages.success(request, f'{item.name} added to laundry.')
            return redirect('laundry_list')
    else:
        form = LaundryItemForm()
        # Filter items not already in laundry
        form.fields['item'].queryset = ClothingItem.objects.filter(
            user=request.user,
            in_laundry=False
        )
    
    return render(request, 'wardrobe/item_form.html', {
        'form': form,
        'title': 'Add to Laundry'
    })


@login_required
def update_laundry_status(request, pk):
    """Update laundry item status"""
    laundry_item = get_object_or_404(LaundryItem, pk=pk, user=request.user)
    
    if request.method == 'POST':
        new_status = request.POST.get('status')
        if new_status in dict(LaundryItem.STATUS_CHOICES):
            laundry_item.status = new_status
            
            # Set timestamps
            from django.utils import timezone
            if new_status == 'WASHING' and not laundry_item.wash_date:
                laundry_item.wash_date = timezone.now()
            elif new_status == 'COMPLETE':
                laundry_item.completed_date = timezone.now()
                # Mark item as clean and available
                item = laundry_item.item
                item.in_laundry = False
                item.save(update_fields=['in_laundry'])
            
            laundry_item.save()
            messages.success(request, f'Status updated to {laundry_item.get_status_display()}')
        
        return redirect('laundry_list')
    
    return redirect('laundry_list')


@login_required
def remove_from_laundry(request, pk):
    """Remove item from laundry tracker"""
    laundry_item = get_object_or_404(LaundryItem, pk=pk, user=request.user)
    
    # Mark item as not in laundry
    item = laundry_item.item
    item.in_laundry = False
    item.save(update_fields=['in_laundry'])
    
    laundry_item.delete()
    messages.success(request, f'{item.name} removed from laundry tracker.')
    
    return redirect('laundry_list')


@login_required
def regenerate_outfit_photo(request, pk):
    """Regenerate outfit photo from items"""
    outfit = get_object_or_404(Outfit, pk=pk, user=request.user)
    
    items = list(outfit.items.all())
    if items:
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
            messages.success(request, 'Outfit photo regenerated successfully!')
        else:
            messages.error(request, 'Failed to generate outfit photo.')
    else:
        messages.warning(request, 'No items in outfit to generate photo.')
    
    return redirect('outfit_detail', pk=pk)
