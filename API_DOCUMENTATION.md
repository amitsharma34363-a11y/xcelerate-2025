# Smart Wardrobe API Documentation

## Overview
The Smart Wardrobe API provides RESTful endpoints for managing your wardrobe and getting AI-powered outfit recommendations.

## Base URL
```
http://localhost:8000/api/
```

## Authentication
All API endpoints require authentication. Use one of these methods:
- Session Authentication (for web browsers)
- Basic Authentication (username:password)

Login endpoint: `http://localhost:8000/api-auth/login/`

## API Endpoints

### 1. Clothing Items

#### List All Items
```http
GET /api/items/
```

**Response:**
```json
{
  "count": 10,
  "results": [
    {
      "id": 1,
      "name": "Blue Denim Jacket",
      "category": "SHIRT",
      "photo": "/media/items/jacket.jpg",
      "color": "Blue",
      "brand": "Levi's",
      "favorite": true,
      "wear_count": 5,
      "created_at": "2024-01-15T10:30:00Z"
    }
  ]
}
```

#### Create Item
```http
POST /api/items/
Content-Type: multipart/form-data

name: "Red Sweater"
category: "SHIRT"
photo: [file]
brand: "H&M"
favorite: false
```

#### Get Items by Category
```http
GET /api/items/by_category/
```

**Response:**
```json
{
  "SHIRT": {
    "label": "Topwear",
    "items": [...]
  },
  "PANTS": {
    "label": "Bottomwear",
    "items": [...]
  }
}
```

#### Toggle Favorite
```http
POST /api/items/{id}/toggle_favorite/
```

### 2. Outfits

#### List Outfits
```http
GET /api/outfits/
```

#### Create Outfit
```http
POST /api/outfits/
Content-Type: application/json

{
  "name": "Business Casual",
  "item_ids": [1, 3, 5],
  "occasion": "WORK",
  "weather_tag": "MILD",
  "planned_date": "2024-12-25"
}
```

#### Get Outfit Calendar
```http
GET /api/outfits/calendar/?year=2024&month=12
```

#### Toggle Sharing
```http
POST /api/outfits/{id}/toggle_share/
```

**Response:**
```json
{
  "status": "success",
  "is_shared": true,
  "share_url": "/share/outfit/abc-123-def-456/"
}
```

#### Get AI Description
```http
GET /api/outfits/{id}/ai_description/
```

**Response:**
```json
{
  "outfit_id": 1,
  "description": "This business casual outfit combines a crisp white shirt with navy slacks, creating a professional yet approachable look. The brown leather shoes add a classic touch that ties the ensemble together perfectly."
}
```

### 3. AI Recommendations

#### Get Outfit Suggestion
```http
POST /api/recommendations/suggest_outfit/
Content-Type: application/json

{
  "occasion": "WORK",
  "weather": "COLD",
  "location": "New York",
  "use_ai": true
}
```

**Response:**
```json
{
  "occasion": "WORK",
  "weather": "COLD",
  "items": [...],
  "name": "Recommendation: Work / Cold",
  "ai_description": "Perfect for a chilly workday, this outfit layers a warm sweater over a collared shirt..."
}
```

#### Get Style Analysis
```http
GET /api/recommendations/style_analysis/?include_suggestions=true
```

**Response:**
```json
{
  "suggestions": "Based on your wardrobe, here are three outfit ideas:\n1. ...\n2. ...\n3. ...\n\nWardrobe gaps:\n- ...\n\nTrend recommendation:\n- ...",
  "wardrobe_stats": {
    "total_items": 25,
    "categories": {
      "SHIRT": 10,
      "PANTS": 8,
      "SHOES": 5,
      "ACCESSORY": 2
    },
    "top_colors": {
      "Blue": 8,
      "Black": 6,
      "White": 5
    }
  }
}
```

#### Generate Weekly Plan
```http
POST /api/recommendations/weekly_plan/
Content-Type: application/json

{
  "start_date": "2024-12-23"
}
```

**Response:**
```json
{
  "week_start": "2024-12-23",
  "daily_outfits": "Monday: Blue shirt + Black pants + Brown shoes\nTuesday: ...",
  "weather_forecast": [
    ["Monday", "Mild"],
    ["Tuesday", "Cold"],
    ...
  ]
}
```

#### Get Fashion Tips
```http
GET /api/recommendations/fashion_tips/?occasion=FORMAL&season=Winter
```

**Response:**
```json
{
  "occasion": "FORMAL",
  "season": "Winter",
  "tips": "1. Layer a wool overcoat...\n2. Choose darker colors...\n3. Add a silk scarf..."
}
```

### 4. Wear Events

#### Track Wear Event
```http
POST /api/wear-events/
Content-Type: application/json

{
  "item": 1,
  "date": "2024-12-20"
}
```

#### Get Wear Statistics
```http
GET /api/wear-events/stats/
```

**Response:**
```json
{
  "most_worn": [...],
  "least_worn": [...],
  "total_items": 25,
  "average_wear_count": 3.2
}
```

## Error Responses

### 401 Unauthorized
```json
{
  "detail": "Authentication credentials were not provided."
}
```

### 503 Service Unavailable
```json
{
  "error": "AI service not available. Please configure OPENAI_API_KEY."
}
```

## Rate Limiting
No rate limiting is currently implemented. Use responsibly.

## Example Usage

### Python
```python
import requests

# Login
session = requests.Session()
session.post('http://localhost:8000/api-auth/login/', data={
    'username': 'user',
    'password': 'pass'
})

# Get recommendations
response = session.post('http://localhost:8000/api/recommendations/suggest_outfit/', json={
    'occasion': 'CASUAL',
    'weather': 'MILD',
    'use_ai': True
})

print(response.json())
```

### JavaScript
```javascript
// Get outfit suggestions
fetch('http://localhost:8000/api/recommendations/suggest_outfit/', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
    'X-CSRFToken': getCookie('csrftoken')
  },
  credentials: 'include',
  body: JSON.stringify({
    occasion: 'WORK',
    weather: 'COLD',
    use_ai: true
  })
})
.then(response => response.json())
.then(data => console.log(data));
```

### cURL
```bash
# Get style analysis
curl -X GET \
  -H "Authorization: Basic dXNlcjpwYXNz" \
  http://localhost:8000/api/recommendations/style_analysis/
```

## Web Interface Endpoints

In addition to the REST API, these web interface endpoints are available:

- `/dashboard/` - View wardrobe
- `/recommend/?use_ai=true` - Get AI recommendations
- `/ai/style-analysis/` - Get comprehensive wardrobe analysis
- `/ai/train/` - Train personalized AI model

## Setup Instructions

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Create `.env` file:
```bash
cp .env.example .env
```

3. Add your OpenAI API key to `.env`:
```
OPENAI_API_KEY=sk-your-api-key-here
```

4. Run migrations:
```bash
python manage.py migrate
```

5. Start server:
```bash
python manage.py runserver
```

6. Access API at: `http://localhost:8000/api/`

## API Browser
Visit `http://localhost:8000/api/` in your browser for an interactive API explorer (requires login).
