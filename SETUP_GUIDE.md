# Smart Wardrobe - Setup Guide

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Environment Variables

Copy the example environment file:
```bash
cp .env.example .env
```

Edit `.env` and add your API keys:
```env
# Required for AI features
OPENAI_API_KEY=sk-your-openai-api-key-here

# Optional
SECRET_KEY=your-secret-key-here
DEBUG=True
```

### 3. Database Setup

Run migrations to create the database:
```bash
python manage.py migrate
```

Create a superuser account:
```bash
python manage.py createsuperuser
```

### 4. Start the Server

```bash
python manage.py runserver
```

Visit: `http://localhost:8000`

---

## 🔑 Getting API Keys

### OpenAI API Key

1. Go to [OpenAI Platform](https://platform.openai.com/)
2. Sign up or log in
3. Navigate to API Keys section
4. Click "Create new secret key"
5. Copy the key and add it to your `.env` file

**Note:** OpenAI API requires a paid account. Free tier may have limitations.

---

## 🤖 AI Features

### What Works Without API Keys

- Basic outfit recommendations (rule-based)
- Color detection from images
- Wardrobe organization
- Outfit calendar
- Manual outfit creation

### What Requires OpenAI API Key

- AI-powered outfit descriptions
- Style analysis and wardrobe insights
- Fashion tips
- Weekly outfit planning
- Advanced recommendations

---

## 📊 API Usage

### REST API Endpoints

Base URL: `http://localhost:8000/api/`

**Available endpoints:**
- `/api/items/` - Manage clothing items
- `/api/outfits/` - Manage outfits
- `/api/recommendations/` - Get AI recommendations
- `/api/wear-events/` - Track wear events

**Interactive API Browser:**
Visit `http://localhost:8000/api/` in your browser after logging in.

See [API_DOCUMENTATION.md](./API_DOCUMENTATION.md) for complete API reference.

---

## 🔧 Automation

### Daily Outfit Suggestions

Generate outfit suggestions for all users:
```bash
python manage.py generate_outfits
```

Generate for specific user:
```bash
python manage.py generate_outfits --user john
```

Generate weekly plan:
```bash
python manage.py generate_outfits --weekly --location "New York"
```

### Scheduling (Windows Task Scheduler)

1. Open Task Scheduler
2. Create Basic Task
3. Set trigger: Daily at 7:00 AM
4. Action: Start a program
5. Program: `python`
6. Arguments: `manage.py generate_outfits --location "Your City"`
7. Start in: `E:\projects\diy smart wardrobe - Copy`

### Scheduling (Linux/Mac cron)

Edit crontab:
```bash
crontab -e
```

Add daily task at 7 AM:
```
0 7 * * * cd /path/to/project && python manage.py generate_outfits --location "Your City"
```

---

## 🎨 Features Overview

### Core Features

1. **Wardrobe Management**
   - Add clothing items with photos
   - Automatic color detection
   - Categorize items (Tops, Bottoms, Shoes, Accessories)
   - Mark favorites

2. **Outfit Creation**
   - Combine items into outfits
   - Plan outfits on calendar
   - Share outfits with others

3. **Smart Recommendations**
   - Weather-based suggestions
   - Occasion-based recommendations
   - Personalized AI recommendations

4. **Analytics**
   - Track wear frequency
   - Most/least worn items
   - Wardrobe statistics

### AI-Powered Features

1. **Style Analysis**
   - Personalized wardrobe insights
   - Gap analysis
   - Trend recommendations

2. **Outfit Descriptions**
   - AI-generated styling tips
   - Outfit explanations
   - Fashion advice

3. **Weekly Planning**
   - Automated weekly outfit suggestions
   - Weather-aware planning
   - Variety optimization

4. **Fashion Tips**
   - Occasion-specific advice
   - Seasonal recommendations
   - Style guidance

---

## 🔒 Security Notes

1. **Never commit `.env` file** - It contains sensitive API keys
2. **Change SECRET_KEY** in production
3. **Set DEBUG=False** in production
4. **Configure ALLOWED_HOSTS** for production deployment
5. **Use HTTPS** in production

---

## 🐛 Troubleshooting

### "AI service not available" error

**Cause:** OpenAI API key not configured or invalid

**Solution:**
1. Check `.env` file exists
2. Verify `OPENAI_API_KEY` is set
3. Ensure API key is valid
4. Check OpenAI account has credits

### Color detection not working

**Cause:** PIL/Pillow not installed correctly

**Solution:**
```bash
pip install --upgrade Pillow
```

### API endpoints return 401 Unauthorized

**Cause:** Not authenticated

**Solution:**
1. Log in via browser first: `http://localhost:8000/api-auth/login/`
2. Or use Basic Auth with username:password
3. Or include session cookie in requests

### Import errors

**Cause:** Missing dependencies

**Solution:**
```bash
pip install -r requirements.txt --upgrade
```

---

## 📱 Usage Examples

### Web Interface

1. **Add Items:**
   - Navigate to Dashboard
   - Click "Add Item"
   - Upload photo (color detected automatically)
   - Fill in details

2. **Get Recommendations:**
   - Click "Get Recommendation"
   - Select occasion and weather
   - Check "Use AI" for enhanced suggestions
   - View outfit with AI description

3. **Style Analysis:**
   - Click "AI Style Analysis" (if available)
   - Review personalized insights
   - See wardrobe statistics
   - Get outfit ideas

### API Usage (Python)

```python
import requests

# Login
session = requests.Session()
session.post('http://localhost:8000/api-auth/login/', data={
    'username': 'your_username',
    'password': 'your_password'
})

# Get AI recommendation
response = session.post(
    'http://localhost:8000/api/recommendations/suggest_outfit/',
    json={
        'occasion': 'WORK',
        'weather': 'COLD',
        'location': 'New York',
        'use_ai': True
    }
)

outfit = response.json()
print(f"Suggested outfit: {outfit['name']}")
print(f"AI says: {outfit['ai_description']}")
```

---

## 🎯 Next Steps

1. ✅ Install and configure
2. ✅ Add your wardrobe items
3. ✅ Set up API key for AI features
4. ✅ Try outfit recommendations
5. ✅ Explore AI style analysis
6. ✅ Set up automation for daily suggestions
7. ✅ Integrate with your apps via API

---

## 📚 Additional Resources

- [API Documentation](./API_DOCUMENTATION.md) - Complete API reference
- [Django Documentation](https://docs.djangoproject.com/)
- [OpenAI API Docs](https://platform.openai.com/docs)
- [Django REST Framework](https://www.django-rest-framework.org/)

---

## 💡 Tips

1. **Start Simple**: Add a few items first, test recommendations
2. **Use AI Wisely**: AI features consume API credits, use when needed
3. **Train the Model**: Use "Train AI" after adding feedback to outfits
4. **Regular Updates**: Keep adding items to improve recommendations
5. **Automation**: Set up daily outfit generation for convenience

---

## ❓ Support

For issues or questions:
1. Check troubleshooting section above
2. Review error messages carefully
3. Ensure all dependencies are installed
4. Verify API keys are configured correctly

Enjoy your smart wardrobe! 🎉
