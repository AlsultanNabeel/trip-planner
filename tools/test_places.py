"""Tests for search_places with the network mocked. Owner: Nabeel."""
from tools import places

GEO_OK = ({"results": [{"place_id": "abc123"}]}, None)


def feature(name, lat=41.0, lon=29.0, fee=None):
    raw = {"fee": fee} if fee else {}
    return {"properties": {"name": name, "lat": lat, "lon": lon, "datasource": {"raw": raw}}}


def setup(monkeypatch, geo, found, key="test-key"):
    calls = []

    def _fake(url, params):
        calls.append((url, params))
        return geo if url == places.GEOCODE_URL else found

    monkeypatch.setenv("PLACES_API_KEY", key)
    monkeypatch.setattr(places, "get_json", _fake)
    return calls


def test_real_places_shape(monkeypatch):
    found = ({"features": [feature("Hagia Sophia"), feature(None), feature("Gulhane Park", fee="no"),
                           feature("Hagia Sophia")]}, None)
    calls = setup(monkeypatch, GEO_OK, found)
    result = places.search_places("Istanbul", "sights")
    assert result["ok"] is True
    assert [p["name"] for p in result["data"]] == ["Hagia Sophia", "Gulhane Park"]
    first = result["data"][0]
    assert first == {"name": "Hagia Sophia", "type": "sights", "indoor": False, "est_cost_usd": 10,
                     "map_url": "https://www.google.com/maps/search/?api=1&query=41.0%2C29.0"}
    assert result["data"][1]["est_cost_usd"] == 0
    assert calls[1][1]["filter"] == "place:abc123"
    assert calls[1][1]["categories"] == "tourism.sights,tourism.attraction"


def test_no_places_found(monkeypatch):
    setup(monkeypatch, GEO_OK, ({"features": []}, None))
    assert places.search_places("Istanbul", "museum") == {"ok": False, "error": "no places found"}


def test_unknown_city(monkeypatch):
    setup(monkeypatch, ({"results": []}, None), None)
    assert places.search_places("Nowhereville", "food") == {"ok": False, "error": "city not found: Nowhereville"}


def test_missing_key(monkeypatch):
    setup(monkeypatch, GEO_OK, None, key="")
    assert places.search_places("Istanbul", "food")["error"] == "PLACES_API_KEY is not set in .env"


def test_bad_input_and_api_error(monkeypatch):
    assert places.search_places("", "food")["ok"] is False
    assert places.search_places("Istanbul", "bars")["error"] == "unknown place type: bars"
    setup(monkeypatch, (None, "the API key was refused"), None)
    assert places.search_places("Istanbul", "food") == {"ok": False, "error": "places: the API key was refused"}


def test_outdoor_includes_beaches(monkeypatch):
    calls = setup(monkeypatch, GEO_OK, ({"features": [feature("Naama Bay")]}, None))
    result = places.search_places("Sharm El Sheikh", "outdoor")
    assert result["data"][0]["name"] == "Naama Bay"
    assert "beach" in calls[1][1]["categories"].split(",")
