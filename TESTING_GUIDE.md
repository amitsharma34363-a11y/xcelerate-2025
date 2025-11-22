# Quick Test Guide

## Testing the AI Features

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Create .env file

```bash
# Copy the example file
copy .env.example .env

# Edit .env and add your OpenAI API key:
# OPENAI_API_KEY=sk-your-key-here
```

### 3. Run Migrations

```bash
python manage.py migrate
python manage.py createsuperuser
```

### 4. Start Server

```bash
python manage.py runserver
```

---

## Testing Checklist

### ✅ Basic Features (No API Key Required)

1. **Login & Dashboard**
   - Visit: http://localhost:8000
   - Login with your credentials
   - Should see dashboard

2. **Add Items**
   - Click "Add Item"
   - Upload a photo
   - Color should be auto-detected
   - Save item

3. **Basic Recommendations**
   - Click "Get Recommendation"
   - Select occasion and weather
   - Should get outfit suggestion (rule-based)

### ✅ AI Features (API Key Required)

4. **AI-Powered Recommendations**
   - Visit: http://localhost:8000/recommend/?use_ai=true
   - Should see outfit with AI description
   - Should see fashion tips

5. **Style Analysis**
   - Visit: http://localhost:8000/ai/style-analysis/
   - Should see personalized wardrobe insights
   - Should see wardrobe stats

6. **API Testing**
   - Visit: http://localhost:8000/api/
   - Login if prompted
   - Browse available endpoints
   - Test recommendations endpoint

### ✅ Management Commands

7. **Generate Outfits**
   ```bash
   # Daily suggestion
   python manage.py generate_outfits --user your_username
   
   # Weekly plan with AI
   python manage.py generate_outfits --user your_username --weekly --location "New York"
   ```

---

## API Testing Examples

### Using cURL

```bash
# Login first (get session cookie)
curl -c cookies.txt -X POST http://localhost:8000/api-auth/login/ \
  -d "username=your_user&password=your_pass"

# Get items
curl -b cookies.txt http://localhost:8000/api/items/

# Get AI recommendation
curl -b cookies.txt -X POST http://localhost:8000/api/recommendations/suggest_outfit/ \
  -H "Content-Type: application/json" \
  -d '{"occasion":"WORK","weather":"COLD","use_ai":true}'

# Get style analysis
curl -b cookies.txt http://localhost:8000/api/recommendations/style_analysis/
```

### Using Python

```python
import requests

# Login
session = requests.Session()
session.post('http://localhost:8000/api-auth/login/', data={
    'username': 'your_user',
    'password': 'your_pass'
})

# Get recommendation with AI
response = session.post(
    'http://localhost:8000/api/recommendations/suggest_outfit/',
    json={
        'occasion': 'CASUAL',
        'weather': 'MILD',
        'use_ai': True
    }
)
print(response.json())

# Get style analysis
analysis = session.get('http://localhost:8000/api/recommendations/style_analysis/')
print(analysis.json())
```

---

## Expected Results

### With AI Enabled (OpenAI API Key Set)

✅ Outfit recommendations include AI descriptions
✅ Fashion tips appear on recommendation page
✅ Style analysis shows personalized insights
✅ Weekly planning generates day-by-day outfits
✅ API returns AI-enhanced responses

### Without AI (No API Key)

✅ Basic outfit recommendations still work
✅ Color detection works
✅ Wardrobe management works
✅ API returns basic data (no AI descriptions)
⚠️ Style analysis shows warning message
⚠️ Weekly planning falls back to basic mode

---

## Troubleshooting Quick Fixes

### "Module not found" errors
```bash
pip install -r requirements.txt --upgrade
```

### "AI service not available"
1. Check .env file exists
2. Verify OPENAI_API_KEY is set
3. Restart server after adding key

### API returns 401
- Login via browser first: http://localhost:8000/api-auth/login/
- Or use session authentication in your code

### Database errors
```bash
python manage.py migrate
```

---

## What to Check

1. ✅ Server starts without errors
2. ✅ Can login and view dashboard
3. ✅ Can add items with photos
4. ✅ Color is auto-detected
5. ✅ Basic recommendations work
6. ✅ AI recommendations work (if key configured)
7. ✅ API endpoints are accessible
8. ✅ Management command runs successfully

---

## Next Steps

After testing:
1. Add more wardrobe items
2. Try different occasions and weather conditions
3. Use the API to integrate with other apps
4. Set up automated daily outfit generation
5. Explore the interactive API browser

Enjoy! 🎉
