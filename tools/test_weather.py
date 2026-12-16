"""Tests for get_weather with the network mocked. Owner: Nabeel."""
from datetime import date, timedelta

from tools import weather

TOMORROW = (date.today() + timedelta(days=1)).isoformat()


def fake_get_json(geo, forecast):
    def _fake(url, params):
        return geo if url == weather.GEOCODE_URL else forecast
    return _fake


GEO_OK = ({"results": [{"latitude": 41.0, "longitude": 29.0}]}, None)


def forecast(t_max=20, t_min=10, rain=70, code=61):
    return ({"daily": {
        "temperature_2m_max": [t_max], "temperature_2m_min": [t_min],
        "precipitation_probability_max": [rain], "weather_code": [code],
    }}, None)


def test_real_forecast_shape(monkeypatch):
    monkeypatch.setattr(weather, "get_json", fake_get_json(GEO_OK, forecast()))
    assert weather.get_weather("Istanbul", TOMORROW) == {
        "ok": True, "data": {"temp_c": 15.0, "condition": "rainy", "rain_chance": 70}}


def test_unknown_city(monkeypatch):
    monkeypatch.setattr(weather, "get_json", fake_get_json(({"results": []}, None), None))
    assert weather.get_weather("Nowhereville", TOMORROW) == {"ok": False, "error": "city not found: Nowhereville"}


def test_service_down(monkeypatch):
    monkeypatch.setattr(weather, "get_json", fake_get_json((None, "the service could not be reached"), None))
    assert weather.get_weather("Istanbul", TOMORROW)["ok"] is False


def test_missing_values_are_not_invented(monkeypatch):
    monkeypatch.setattr(weather, "get_json", fake_get_json(GEO_OK, forecast(rain=None)))
    assert weather.get_weather("Istanbul", TOMORROW) == {"ok": False, "error": "no forecast for that date"}


def test_bad_and_out_of_range_dates():
    assert weather.get_weather("Istanbul", "20-12-2026")["error"] == "date must be YYYY-MM-DD"
    past = (date.today() - timedelta(days=1)).isoformat()
    assert weather.get_weather("Istanbul", past)["error"] == "date is in the past"
    far = (date.today() + timedelta(days=30)).isoformat()
    assert "next 16 days" in weather.get_weather("Istanbul", far)["error"]


def test_conditions():
    assert weather._condition(0) == "sunny"
    assert weather._condition(2) == "cloudy"
    assert weather._condition(80) == "rainy"
    assert weather._condition(73) == "snowy"
    assert weather._condition(95) == "stormy"
