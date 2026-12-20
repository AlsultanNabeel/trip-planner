"""Places tool. Owner: Nabeel. Uses Geoapify Places (free, no card). Needs PLACES_API_KEY in .env."""
from urllib.parse import quote_plus

from ._http import env, get_json

GEOCODE_URL = "https://api.geoapify.com/v1/geocode/search"
PLACES_URL = "https://api.geoapify.com/v2/places"
MAX_RESULTS = 10

# Contract type -> Geoapify categories.
CATEGORIES = {
    "sights": "tourism.sights,tourism.attraction",
    "food": "catering.restaurant,catering.cafe",
    "museum": "entertainment.museum",
    "outdoor": "leisure.park,natural,beach",
    "shopping": "commercial.shopping_mall,commercial.marketplace",
}
PLACE_TYPES = set(CATEGORIES)
INDOOR_TYPES = {"food", "museum", "shopping"}

# Geoapify has no prices, so est_cost_usd is a rough typical cost per person for the type.
# A place marked free (fee=no) costs 0.
TYPICAL_COST_USD = {"sights": 10, "food": 15, "museum": 12, "outdoor": 0, "shopping": 0}


def _city_place_id(city: str, key: str):
    data, err = get_json(GEOCODE_URL, {"text": city, "type": "city", "format": "json", "limit": 1, "apiKey": key})
    if err:
        return None, f"places: {err}"
    results = (data or {}).get("results") or []
    if not results or not results[0].get("place_id"):
        return None, f"city not found: {city}"
    return results[0]["place_id"], None


def _to_place(props: dict, type: str):
    name = props.get("name")
    lat, lon = props.get("lat"), props.get("lon")
    if not name or lat is None or lon is None:
        return None
    raw = (props.get("datasource") or {}).get("raw") or {}
    cost = 0 if raw.get("fee") == "no" else TYPICAL_COST_USD[type]
    return {
        "name": name,
        "type": type,
        "indoor": type in INDOOR_TYPES,
        "est_cost_usd": cost,
        "map_url": "https://www.google.com/maps/search/?api=1&query=" + quote_plus(f"{lat},{lon}"),
    }


def search_places(city: str, type: str) -> dict:
    """Finds places to visit or eat in a city.

    Input: city (text), type ("sights|food|museum|outdoor|shopping").
    Output data: list of {"name", "type", "indoor", "est_cost_usd", "map_url"}.
    est_cost_usd is a typical cost for that type of place, not an exact price.
    Empty result: {"ok": False, "error": "no places found"}.
    """
    if not city:
        return {"ok": False, "error": "city is required"}
    if type not in PLACE_TYPES:
        return {"ok": False, "error": f"unknown place type: {type}"}
    key = env("PLACES_API_KEY")
    if not key:
        return {"ok": False, "error": "PLACES_API_KEY is not set in .env"}

    place_id, err = _city_place_id(city, key)
    if err:
        return {"ok": False, "error": err}
    data, err = get_json(PLACES_URL, {
        "categories": CATEGORIES[type],
        "filter": f"place:{place_id}",
        "limit": MAX_RESULTS * 2,  # some results have no name and are skipped
        "apiKey": key,
    })
    if err:
        return {"ok": False, "error": f"places: {err}"}

    places, seen = [], set()
    for feature in (data or {}).get("features") or []:
        place = _to_place(feature.get("properties") or {}, type)
        if place and place["name"] not in seen:
            seen.add(place["name"])
            places.append(place)
        if len(places) == MAX_RESULTS:
            break
    if not places:
        return {"ok": False, "error": "no places found"}
    return {"ok": True, "data": places}
