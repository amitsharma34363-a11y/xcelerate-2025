"""
AI Color Recognition Module
Extracts dominant color from clothing item images and converts to color names
"""
from PIL import Image
import colorsys


def rgb_to_color_name(r, g, b):
    """
    Convert RGB values to a human-readable color name
    """
    # Normalize RGB values
    r, g, b = r / 255.0, g / 255.0, b / 255.0
    
    # Convert to HSV for better color classification
    h, s, v = colorsys.rgb_to_hsv(r, g, b)
    
    # Color classification based on HSV values
    if v < 0.2:
        return "Black"
    elif v > 0.9 and s < 0.1:
        return "White"
    elif s < 0.2:
        if v > 0.7:
            return "Light Gray"
        elif v > 0.4:
            return "Gray"
        else:
            return "Dark Gray"
    elif h < 0.05 or h > 0.95:
        if s > 0.7 and v > 0.5:
            return "Red"
        elif s > 0.5:
            return "Dark Red"
        else:
            return "Pink"
    elif 0.05 <= h < 0.15:
        if v > 0.7:
            return "Orange"
        else:
            return "Brown"
    elif 0.15 <= h < 0.25:
        if v > 0.6:
            return "Yellow"
        else:
            return "Olive"
    elif 0.25 <= h < 0.45:
        if v > 0.5:
            return "Green"
        else:
            return "Dark Green"
    elif 0.45 <= h < 0.55:
        if v > 0.6:
            return "Cyan"
        else:
            return "Teal"
    elif 0.55 <= h < 0.7:
        if v > 0.5:
            return "Blue"
        else:
            return "Navy"
    elif 0.7 <= h < 0.85:
        if v > 0.6:
            return "Purple"
        else:
            return "Dark Purple"
    else:
        if v > 0.6:
            return "Magenta"
        else:
            return "Maroon"


def get_dominant_color(image_path):
    """
    Extract the dominant color from an image file
    Returns a color name string
    """
    try:
        # Open and resize image for faster processing
        img = Image.open(image_path)
        img = img.convert('RGB')
        
        # Resize to speed up processing (max 200px on longest side)
        img.thumbnail((200, 200), Image.Resampling.LANCZOS)
        
        # Get all pixels
        pixels = list(img.getdata())
        
        # Calculate average RGB
        total_r, total_g, total_b = 0, 0, 0
        count = len(pixels)
        
        for r, g, b in pixels:
            total_r += r
            total_g += g
            total_b += b
        
        avg_r = int(total_r / count)
        avg_g = int(total_g / count)
        avg_b = int(total_b / count)
        
        # Convert to color name
        color_name = rgb_to_color_name(avg_r, avg_g, avg_b)
        
        return color_name
        
    except Exception as e:
        # Fallback if image processing fails
        print(f"Color recognition error: {e}")
        return "Unknown"


