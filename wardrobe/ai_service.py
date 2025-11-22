"""
AI Service Module - OpenAI Integration
Provides AI-powered outfit recommendations and style advice
"""
from django.conf import settings
from openai import OpenAI
import json


def get_openai_client():
    """Initialize and return OpenAI client"""
    api_key = settings.OPENAI_API_KEY
    if not api_key:
        return None
    return OpenAI(api_key=api_key)


def generate_outfit_description(items, occasion, weather):
    """
    Generate a natural language description of an outfit using AI
    
    Args:
        items: List of ClothingItem objects
        occasion: String (e.g., 'CASUAL', 'WORK', 'FORMAL')
        weather: String (e.g., 'HOT', 'MILD', 'COLD', 'RAIN')
    
    Returns:
        String description or None if API not available
    """
    client = get_openai_client()
    if not client:
        return None
    
    try:
        items_desc = ", ".join([f"{item.name} ({item.color} {item.category.lower()})" for item in items])
        
        prompt = f"""You are a professional fashion stylist. Describe this outfit in 2-3 sentences:

Items: {items_desc}
Occasion: {occasion.title()}
Weather: {weather.title()}

Provide styling tips and explain why this combination works well."""

        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are a professional fashion stylist who provides concise, helpful outfit advice."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=150,
            temperature=0.7
        )
        
        return response.choices[0].message.content.strip()
    
    except Exception as e:
        print(f"OpenAI API error: {e}")
        return None


def get_style_suggestions(user_items, preferences=None):
    """
    Get AI-powered style suggestions based on user's wardrobe
    
    Args:
        user_items: QuerySet of ClothingItem objects
        preferences: Optional dict with user preferences
    
    Returns:
        Dict with suggestions or None if API not available
    """
    client = get_openai_client()
    if not client:
        return None
    
    try:
        # Analyze wardrobe composition
        categories = {}
        colors = {}
        brands = set()
        
        for item in user_items:
            categories[item.category] = categories.get(item.category, 0) + 1
            if item.color:
                colors[item.color] = colors.get(item.color, 0) + 1
            if item.brand:
                brands.add(item.brand)
        
        wardrobe_summary = f"""
Wardrobe Summary:
- Total items: {user_items.count()}
- Categories: {', '.join([f"{k}: {v}" for k, v in categories.items()])}
- Top colors: {', '.join(sorted(colors.keys(), key=colors.get, reverse=True)[:5])}
- Brands: {', '.join(list(brands)[:5]) if brands else 'Various'}
"""
        
        prompt = f"""{wardrobe_summary}

As a fashion consultant, provide:
1. Three specific outfit combination ideas
2. Gaps in the wardrobe (missing essential items)
3. One trend recommendation that would complement this wardrobe

Keep it concise and actionable."""

        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are a professional fashion consultant providing personalized wardrobe advice."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=300,
            temperature=0.8
        )
        
        suggestions_text = response.choices[0].message.content.strip()
        
        return {
            'suggestions': suggestions_text,
            'wardrobe_stats': {
                'total_items': user_items.count(),
                'categories': categories,
                'top_colors': dict(sorted(colors.items(), key=lambda x: x[1], reverse=True)[:5])
            }
        }
    
    except Exception as e:
        print(f"OpenAI API error: {e}")
        return None


def analyze_item_image(image_path):
    """
    Use AI to analyze clothing item image for advanced attributes
    
    Args:
        image_path: Path to the image file
    
    Returns:
        Dict with analysis results or None if API not available
    """
    client = get_openai_client()
    if not client:
        return None
    
    try:
        import base64
        
        # Read and encode image
        with open(image_path, 'rb') as image_file:
            image_data = base64.b64encode(image_file.read()).decode('utf-8')
        
        response = client.chat.completions.create(
            model="gpt-4-vision-preview",
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": "Analyze this clothing item and provide: 1) Item type/category, 2) Primary color, 3) Pattern/style, 4) Formality level (casual/business casual/formal). Be concise."
                        },
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/jpeg;base64,{image_data}"
                            }
                        }
                    ]
                }
            ],
            max_tokens=150
        )
        
        analysis = response.choices[0].message.content.strip()
        
        return {
            'analysis': analysis,
            'raw_response': analysis
        }
    
    except Exception as e:
        print(f"OpenAI Vision API error: {e}")
        return None


def generate_weekly_outfits(user, start_date, weather_forecast=None):
    """
    Generate a week's worth of outfit suggestions using AI
    
    Args:
        user: User object
        start_date: Starting date for the week
        weather_forecast: Optional list of weather conditions for each day
    
    Returns:
        List of daily outfit suggestions
    """
    client = get_openai_client()
    if not client:
        return None
    
    try:
        from .models import ClothingItem
        
        items = ClothingItem.objects.filter(user=user)
        
        # Create wardrobe inventory
        inventory = {
            'shirts': list(items.filter(category='SHIRT').values('name', 'color', 'brand')[:10]),
            'pants': list(items.filter(category='PANTS').values('name', 'color', 'brand')[:10]),
            'shoes': list(items.filter(category='SHOES').values('name', 'color', 'brand')[:10]),
            'accessories': list(items.filter(category='ACCESSORY').values('name', 'color', 'brand')[:10])
        }
        
        weather_info = weather_forecast or ['Mild'] * 7
        days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        
        prompt = f"""Create a weekly outfit plan based on this wardrobe:

Shirts: {', '.join([f"{item['color']} {item['name']}" for item in inventory['shirts'][:5]])}
Pants: {', '.join([f"{item['color']} {item['name']}" for item in inventory['pants'][:5]])}
Shoes: {', '.join([item['name'] for item in inventory['shoes'][:5]])}

Weather forecast: {', '.join([f"{day}: {weather}" for day, weather in zip(days, weather_info)])}

Provide 7 daily outfit combinations (one per day) ensuring variety and no item is used more than twice. Format each as:
Day: Top + Bottom + Shoes"""

        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are a personal stylist creating diverse weekly outfit plans."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=400,
            temperature=0.9
        )
        
        weekly_plan = response.choices[0].message.content.strip()
        
        return {
            'week_start': start_date,
            'daily_outfits': weekly_plan,
            'weather_forecast': list(zip(days, weather_info))
        }
    
    except Exception as e:
        print(f"OpenAI API error: {e}")
        return None


def get_fashion_tips(occasion, season=None):
    """
    Get general fashion tips for specific occasions
    
    Args:
        occasion: String (e.g., 'CASUAL', 'WORK', 'FORMAL', 'PARTY')
        season: Optional season (Spring, Summer, Fall, Winter)
    
    Returns:
        String with fashion tips or None if API not available
    """
    client = get_openai_client()
    if not client:
        return None
    
    try:
        season_context = f" for {season}" if season else ""
        
        prompt = f"Provide 3 quick fashion tips for {occasion.lower()} occasions{season_context}. Keep it under 100 words."
        
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are a fashion expert providing practical styling advice."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=120,
            temperature=0.7
        )
        
        return response.choices[0].message.content.strip()
    
    except Exception as e:
        print(f"OpenAI API error: {e}")
        return None
