"""Places tool. Owner: Nabeel. STUB: returns fake data until a real API is wired in."""

PLACE_TYPES = {"sights", "food", "museum", "outdoor", "shopping"}


def search_places(city: str, type: str) -> dict:
    """Finds places to visit or eat in a city.

    Input: city (text), type ("sights|food|museum|outdoor|shopping").
    Output data: list of {"name", "type", "indoor", "est_cost_usd", "map_url"}.
    Empty result: {"ok": False, "error": "no places found"}.
    """
    if not city:
        return {"ok": False, "error": "city is required"}
    if type not in PLACE_TYPES:
        return {"ok": False, "error": f"unknown place type: {type}"}
    # TODO(Nabeel): call the real places API with PLACES_API_KEY.
    return {
        "ok": True,
        "data": [
            {
                "name": f"Sample {type} place in {city}",
                "type": type,
                "indoor": type in {"museum", "shopping", "food"},
                "est_cost_usd": 15,
                "map_url": "https://maps.google.com/?q=" + city.replace(" ", "+"),
            }
        ],
    }
