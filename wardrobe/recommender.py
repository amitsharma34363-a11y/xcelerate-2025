from .models import ClothingItem, Outfit
import requests
import os
import json
import math

OPEN_METEO_GEOCODE = "https://geocoding-api.open-meteo.com/v1/search?name={name}&count=1"
OPEN_METEO_WEATHER = "https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current=temperature_2m,precipitation,weather_code"


def geocode_location(name):
    try:
        r = requests.get(OPEN_METEO_GEOCODE.format(name=name), timeout=5)
        data = r.json()
        if data.get("results"):
            res = data["results"][0]
            return res["latitude"], res["longitude"]
    except Exception:
        pass
    return None, None


def weather_tag_for_location(name):
    lat, lon = geocode_location(name)
    if not lat or not lon:
        return 'MILD'
    try:
        r = requests.get(OPEN_METEO_WEATHER.format(lat=lat, lon=lon), timeout=5)
        cur = r.json().get("current", {})
        temp = cur.get("temperature_2m")
        precip = cur.get("precipitation", 0)
        if precip and precip > 0:
            return 'RAIN'
        if temp is not None:
            if temp >= 28:
                return 'HOT'
            elif temp <= 12:
                return 'COLD'
        return 'MILD'
    except Exception:
        return 'MILD'



# ML helpers
OCCASIONS = ['CASUAL', 'WORK', 'FORMAL', 'SPORT', 'PARTY']
WEATHERS = ['HOT', 'MILD', 'COLD', 'RAIN']
CATS = ['SHIRT', 'PANTS', 'SHOES']


def _model_path(user):
    base = os.path.join('media', 'models')
    os.makedirs(base, exist_ok=True)
    return os.path.join(base, f'user_{user.id}_style.json')


def _one_hot(value, choices):
    return [1 if value == c else 0 for c in choices]


def _features_from_items(items, weather, occasion):
    cats_present = {c: 0 for c in CATS}
    wear_counts = []
    favs = 0
    has_accessory = 0
    for it in items:
        if it.category in cats_present:
            cats_present[it.category] = 1
        if it.category == 'ACCESSORY':
            has_accessory = 1
        wear_counts.append(it.wear_count)
        favs += 1 if it.favorite else 0
    avg_wear = (sum(wear_counts) / len(wear_counts)) if wear_counts else 0.0
    fav_ratio = (favs / max(len(items), 1))
    return (
        _one_hot(occasion, OCCASIONS)
        + _one_hot(weather, WEATHERS)
        + [cats_present['SHIRT'], cats_present['PANTS'], cats_present['SHOES']]
        + [has_accessory, avg_wear, fav_ratio]
    )


def train_style_model(user):
    X, y = [], []
    qs = Outfit.objects.filter(user=user)
    for o in qs:
        fbs = list(o.feedbacks.all())
        if not fbs:
            continue
        avg_rating = sum(f.rating for f in fbs) / len(fbs)
        label = 1 if avg_rating >= 4 else 0
        items = list(o.items.all())
        x = _features_from_items(items, o.weather_tag, o.occasion)
        X.append(x)
        y.append(label)
    if not X:
        # Baseline weights prefer favorites and low repeats
        w = [0.0]*len(_features_from_items([], 'MILD', 'CASUAL'))
        # occasion one-hot length
        oc_len = len(OCCASIONS)
        we_len = len(WEATHERS)
        # encourage having core categories
        base_idx = oc_len + we_len
        w[base_idx + 0] = 0.2
        w[base_idx + 1] = 0.2
        w[base_idx + 2] = 0.2
        # accessory, avg_wear, fav_ratio
        w[base_idx + 3] = 0.1
        w[base_idx + 4] = -0.5
        w[base_idx + 5] = 0.8
        model_data = {"weights": w, "bias": 0.0}
        with open(_model_path(user), 'w') as f:
            json.dump(model_data, f)
        return True
    # Train simple logistic regression by gradient descent
    n_features = len(X[0])
    w = [0.0]*n_features
    b = 0.0
    lr = 0.1
    epochs = 300
    for _ in range(epochs):
        dw = [0.0]*n_features
        db = 0.0
        for xi, yi in zip(X, y):
            z = sum(wi*xi_j for wi, xi_j in zip(w, xi)) + b
            yhat = 1.0 / (1.0 + math.exp(-z))
            err = (yhat - yi)
            for j in range(n_features):
                dw[j] += err * xi[j]
            db += err
        m = float(len(X))
        for j in range(n_features):
            w[j] -= lr * (dw[j] / m)
        b -= lr * (db / m)
    model_data = {"weights": w, "bias": b}
    try:
        with open(_model_path(user), 'w') as f:
            json.dump(model_data, f)
        return True
    except Exception:
        return False


def _load_model(user):
    path = _model_path(user)
    if os.path.exists(path):
        try:
            with open(path, 'r') as f:
                return json.load(f)
        except Exception:
            return None
    return None


def _score_items(user, items, weather, occasion):
    model = _load_model(user)
    if not model:
        return None
    x = _features_from_items(items, weather, occasion)
    w = model.get("weights")
    b = model.get("bias", 0.0)
    if not w:
        return None
    z = sum(wi*xi for wi, xi in zip(w, x)) + b
    try:
        prob = 1.0 / (1.0 + math.exp(-z))
        return float(prob)
    except Exception:
        return None


def suggest_outfit(user, weather='MILD', occasion='CASUAL', preferences=None):
    items = ClothingItem.objects.filter(user=user)

    # Occasion-based selection strategy
    # Use different selection indices to ensure variety across occasions
    occasion_index_map = {
        'CASUAL': 0,    # First item (most favorite, most worn)
        'WORK': 1,      # Second item
        'FORMAL': -1,   # Last item (less worn, more preserved)
        'SPORT': 0,     # First item (comfortable, well-worn)
        'PARTY': 2,     # Third item (variety)
    }
    
    selection_index = occasion_index_map.get(occasion, 0)
    
    # Get candidates - more items for better variety
    if occasion == 'FORMAL':
        # Formal: prefer less worn items (more preserved)
        shirts = list(items.filter(category='SHIRT').order_by('-favorite', 'wear_count')[:8])
        pants = list(items.filter(category='PANTS').order_by('-favorite', 'wear_count')[:8])
        shoes = list(items.filter(category='SHOES').order_by('-favorite', 'wear_count')[:8])
    else:
        # Other occasions: prefer favorites and well-worn items
        shirts = list(items.filter(category='SHIRT').order_by('-favorite', '-wear_count')[:8])
        pants = list(items.filter(category='PANTS').order_by('-favorite', '-wear_count')[:8])
        shoes = list(items.filter(category='SHOES').order_by('-favorite', '-wear_count')[:8])
    
    accessory = items.filter(category='ACCESSORY').order_by('-favorite', 'wear_count').first()

    # Select items based on occasion index
    def safe_get(lst, idx):
        if not lst:
            return None
        if idx < 0:
            idx = len(lst) + idx  # Negative index from end
        if 0 <= idx < len(lst):
            return lst[idx]
        return lst[0] if lst else None
    
    # Primary selection based on occasion
    selected_shirt = safe_get(shirts, selection_index)
    selected_pants = safe_get(pants, selection_index)
    selected_shoes = safe_get(shoes, selection_index)
    
    # For variety, try different combinations
    candidates = []
    
    # Strategy 1: Use occasion-based index
    if selected_shirt and selected_pants and selected_shoes:
        candidates.append([selected_shirt, selected_pants, selected_shoes])
    
    # Strategy 2: Mix items from different positions for variety
    if len(shirts) > 1 and len(pants) > 1 and len(shoes) > 1:
        # Try mixing: shirt from position, pants from different position
        mix_shirt = safe_get(shirts, (selection_index + 1) % len(shirts) if shirts else 0)
        mix_pants = safe_get(pants, selection_index)
        mix_shoes = safe_get(shoes, (selection_index - 1) % len(shoes) if shoes else 0)
        if mix_shirt and mix_pants and mix_shoes:
            candidates.append([mix_shirt, mix_pants, mix_shoes])
    
    # Strategy 3: Fallback to first available items
    if not candidates:
        fallback = []
        if shirts:
            fallback.append(shirts[0])
        if pants:
            fallback.append(pants[0])
        if shoes:
            fallback.append(shoes[0])
        if fallback:
            candidates.append(fallback)
    
    # Add accessory if needed
    for combo in candidates:
        if weather == 'COLD' and accessory and accessory not in combo:
            combo.append(accessory)
    
    # Score all candidates with ML model
    best = candidates[0] if candidates else []
    best_score = _score_items(user, best, weather, occasion) or -1
    
    for combo in candidates:
        if not combo:
            continue
        combo = list(dict.fromkeys(combo))  # Remove duplicates
        score = _score_items(user, combo, weather, occasion)
        if score is not None and score > best_score:
            best_score = score
            best = combo
        elif score is None and best_score == -1:
            # If no ML model, prefer combinations with more items
            if len(combo) > len(best):
                best = combo
    
    # If still no good selection, try exhaustive search on smaller pool
    if not best or len(best) < 2:
        for s in shirts[:3] or [None]:
            for p in pants[:3] or [None]:
                for sh in shoes[:3] or [None]:
                    combo = [x for x in [s, p, sh] if x]
                    if len(combo) >= 2:  # At least 2 items
                        if weather == 'COLD' and accessory:
                            combo.append(accessory)
                        combo = list(dict.fromkeys(combo))
                        score = _score_items(user, combo, weather, occasion)
                        if score is not None and score > best_score:
                            best_score = score
                            best = combo
                        elif not best or len(combo) > len(best):
                            best = combo
                        break
                if best and len(best) >= 2:
                    break
            if best and len(best) >= 2:
                break

    name = f'Recommendation: {occasion.title()} / {weather.title()}'
    return {'name': name, 'items': best}
