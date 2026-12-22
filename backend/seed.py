# backend/seed.py - V2 for REAL dataset
import json, math, pathlib

BASE = pathlib.Path(__file__).parent
DATA_DIR = BASE.parent / "data"

CITY_CENTRE = {
    "Bengaluru": (12.9716, 77.5946),
    "Chennai": (13.0827, 80.2707),
    "Delhi": (28.7041, 77.1025),
    "Hyderabad": (17.3850, 78.4867),
    "Mumbai": (19.0760, 72.8777),
    "Pune": (18.5204, 73.8567),
}

def haversine_km(lat1, lng1, lat2, lng2):
    R = 6371
    dlat = math.radians(lat2 - lat1)
    dlng = math.radians(lng2 - lng1)
    a = math.sin(dlat/2)**2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlng/2)**2
    return 2 * R * math.asin(math.sqrt(a))

def normalize_dish(d):
    veg_type = d.get("veg_type", "veg")
    allergens = d.get("allergens") or []
    if isinstance(allergens, str):
        allergens = [a.strip() for a in allergens.split(",") if a.strip()]
    return {
        **d,
        "is_veg": veg_type == "veg",
        "is_egg": veg_type == "egg",
        "has_meat": veg_type == "nonveg",
        "is_jain_friendly": bool(d.get("jain_friendly", False)),
        "prep_time_min": int(d.get("prep_minutes", 15)),
        "allergens": [a.lower() for a in allergens],
    }

def normalize_restaurant(r):
    return {**r, "is_open": bool(r.get("is_open", True))}

def load_dataset():
    r_path = DATA_DIR / "restaurants.json"
    d_path = DATA_DIR / "dishes.json"
    if not r_path.exists():
        raise FileNotFoundError("Put restaurants.json in data/ folder")
    restaurants = [normalize_restaurant(x) for x in json.loads(r_path.read_text())]
    dishes = [normalize_dish(x) for x in json.loads(d_path.read_text())]
    print(f"Loaded REAL: {len(restaurants)} restaurants, {len(dishes)} dishes")
    return restaurants, dishes

def load_intents():
    p = DATA_DIR / "intents.json"
    return json.loads(p.read_text()) if p.exists() else []

if __name__ == "__main__":
    r, d = load_dataset()
    print(r[0])
    print(d[0])