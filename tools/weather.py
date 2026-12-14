"""Weather tool. Owner: Nabeel. STUB: returns fake data until a real API is wired in."""


def get_weather(city: str, date: str) -> dict:
    """Returns the weather forecast for a city on a given day.

    Input: city (text), date ("YYYY-MM-DD").
    Output data: {"temp_c": number, "condition": "sunny|rainy|cloudy|...", "rain_chance": 0-100}
    """
    if not city or not date:
        return {"ok": False, "error": "city and date are required"}
    # TODO(Nabeel): call the real weather API with WEATHER_API_KEY.
    return {"ok": True, "data": {"temp_c": 22, "condition": "sunny", "rain_chance": 10}}
