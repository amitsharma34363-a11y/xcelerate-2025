"""
Outfit Photo Generator
Automatically creates outfit photos by combining clothing item images
"""
from PIL import Image, ImageDraw, ImageFont
import os
from django.conf import settings
from io import BytesIO
from django.core.files.base import ContentFile


def generate_outfit_photo(items, outfit_name="Outfit"):
    """
    Generate a combined outfit photo from clothing items
    
    Args:
        items: QuerySet or list of ClothingItem objects
        outfit_name: Name for the generated outfit
    
    Returns:
        ContentFile object ready to save to ImageField, or None if failed
    """
    try:
        # Filter items with photos
        item_photos = []
        for item in items:
            if item.photo and os.path.exists(item.photo.path):
                item_photos.append({
                    'path': item.photo.path,
                    'name': item.name,
                    'category': item.category
                })
        
        if not item_photos:
            return None
        
        # Layout configuration
        img_size = 300  # Size for each item
        padding = 20
        grid_cols = min(len(item_photos), 3)  # Max 3 columns
        grid_rows = (len(item_photos) + grid_cols - 1) // grid_cols
        
        # Calculate canvas size
        canvas_width = (img_size * grid_cols) + (padding * (grid_cols + 1))
        canvas_height = (img_size * grid_rows) + (padding * (grid_rows + 1)) + 60  # Extra for title
        
        # Create canvas
        canvas = Image.new('RGB', (canvas_width, canvas_height), color='white')
        draw = ImageDraw.Draw(canvas)
        
        # Add title
        try:
            font = ImageFont.truetype("arial.ttf", 32)
        except:
            font = ImageFont.load_default()
        
        # Draw title
        title_bbox = draw.textbbox((0, 0), outfit_name, font=font)
        title_width = title_bbox[2] - title_bbox[0]
        title_x = (canvas_width - title_width) // 2
        draw.text((title_x, 15), outfit_name, fill='black', font=font)
        
        # Place item photos
        y_offset = 60 + padding
        for idx, photo_info in enumerate(item_photos):
            row = idx // grid_cols
            col = idx % grid_cols
            
            # Load and resize image
            img = Image.open(photo_info['path'])
            img = img.convert('RGB')
            
            # Resize maintaining aspect ratio
            img.thumbnail((img_size, img_size), Image.Resampling.LANCZOS)
            
            # Center the image in its cell
            img_width, img_height = img.size
            x_pos = padding + (col * (img_size + padding)) + (img_size - img_width) // 2
            y_pos = y_offset + (row * (img_size + padding)) + (img_size - img_height) // 2
            
            # Paste image
            canvas.paste(img, (x_pos, y_pos))
            
            # Add label below image
            try:
                label_font = ImageFont.truetype("arial.ttf", 16)
            except:
                label_font = ImageFont.load_default()
            
            label_text = photo_info['name'][:20]  # Truncate long names
            label_bbox = draw.textbbox((0, 0), label_text, font=label_font)
            label_width = label_bbox[2] - label_bbox[0]
            label_x = padding + (col * (img_size + padding)) + (img_size - label_width) // 2
            label_y = y_pos + img_height + 5
            
            draw.text((label_x, label_y), label_text, fill='#333333', font=label_font)
        
        # Save to BytesIO
        output = BytesIO()
        canvas.save(output, format='JPEG', quality=85)
        output.seek(0)
        
        # Create ContentFile
        filename = f"outfit_{outfit_name.replace(' ', '_')}.jpg"
        return ContentFile(output.read(), name=filename)
        
    except Exception as e:
        print(f"Error generating outfit photo: {e}")
        return None


def create_simple_collage(items, max_items=4):
    """
    Create a simple 2x2 collage of items
    
    Args:
        items: List of ClothingItem objects
        max_items: Maximum number of items to include
    
    Returns:
        ContentFile object or None
    """
    try:
        # Get items with photos
        valid_items = [item for item in items[:max_items] if item.photo and os.path.exists(item.photo.path)]
        
        if not valid_items:
            return None
        
        # Configuration
        thumb_size = 250
        canvas_size = 500
        
        # Create 2x2 grid
        canvas = Image.new('RGB', (canvas_size, canvas_size), color='#f5f5f5')
        
        positions = [
            (0, 0),           # Top-left
            (250, 0),         # Top-right
            (0, 250),         # Bottom-left
            (250, 250)        # Bottom-right
        ]
        
        for idx, item in enumerate(valid_items[:4]):
            img = Image.open(item.photo.path)
            img = img.convert('RGB')
            img.thumbnail((thumb_size, thumb_size), Image.Resampling.LANCZOS)
            
            # Center in quadrant
            img_width, img_height = img.size
            x_offset = (thumb_size - img_width) // 2
            y_offset = (thumb_size - img_height) // 2
            
            pos_x, pos_y = positions[idx]
            canvas.paste(img, (pos_x + x_offset, pos_y + y_offset))
        
        # Save to BytesIO
        output = BytesIO()
        canvas.save(output, format='JPEG', quality=90)
        output.seek(0)
        
        return ContentFile(output.read(), name="outfit_collage.jpg")
        
    except Exception as e:
        print(f"Error creating collage: {e}")
        return None
