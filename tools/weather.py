"""Weather tool. Owner: Nabeel. Uses Open-Meteo, which is free and needs no API key."""
from datetime import date as _date

from ._http import get_json

GEOCODE_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
MAX_DAYS_AHEAD = 15  # Open-Meteo forecasts today plus 15 days.


def _condition(code: int) -> str:
    """Maps a WMO weather code to the contract's condition words."""
    if code == 0:
        return "sunny"
    if code in (1, 2, 3):
        return "cloudy"
    if code in (45, 48):
        return "foggy"
    if code in (71, 73, 75, 77, 85, 86):
        return "snowy"
    if code in (95, 96, 99):
        return "stormy"
    if 51 <= code <= 82:
        return "rainy"
    return "cloudy"


def geocode(city: str):
    """Returns ((lat, lon), None) for a city, or (None, error)."""
    data, err = get_json(GEOCODE_URL, {"name": city, "count": 1, "format": "json"})
    if err:
        return None, f"weather: {err}"
    results = (data or {}).get("results") or []
    if not results:
        return None, f"city not found: {city}"
    return (results[0]["latitude"], results[0]["longitude"]), None


def get_weather(city: str, date: str) -> dict:
    """Returns the weather forecast for a city on a given day.

    Input: city (text), date ("YYYY-MM-DD").
    Output data: {"temp_c": number, "condition": "sunny|rainy|cloudy|...", "rain_chance": 0-100}
    Only the next 16 days can be forecast; other dates return ok: false.
    """
    if not city or not date:
        return {"ok": False, "error": "city and date are required"}
    try:
        day = _date.fromisoformat(date)
    except (TypeError, ValueError):
        return {"ok": False, "error": "date must be YYYY-MM-DD"}
    ahead = (day - _date.today()).days
    if ahead < 0:
        return {"ok": False, "error": "date is in the past"}
    if ahead > MAX_DAYS_AHEAD:
        return {"ok": False, "error": "forecast is only available for the next 16 days"}

    coords, err = geocode(city)
    if err:
        return {"ok": False, "error": err}
    lat, lon = coords
    data, err = get_json(FORECAST_URL, {
        "latitude": lat,
        "longitude": lon,
        "daily": "temperature_2m_max,temperature_2m_min,precipitation_probability_max,weather_code",
        "timezone": "auto",
        "start_date": date,
        "end_date": date,
    })
    if err:
        return {"ok": False, "error": f"weather: {err}"}
    try:
        daily = data["daily"]
        t_max = daily["temperature_2m_max"][0]
        t_min = daily["temperature_2m_min"][0]
        rain = daily["precipitation_probability_max"][0]
        code = daily["weather_code"][0]
        if None in (t_max, t_min, rain, code):
            raise ValueError
    except (KeyError, IndexError, TypeError, ValueError):
        return {"ok": False, "error": "no forecast for that date"}
    return {
        "ok": True,
        "data": {
            "temp_c": round((t_max + t_min) / 2, 1),
            "condition": _condition(int(code)),
            "rain_chance": int(rain),
        },
    }
