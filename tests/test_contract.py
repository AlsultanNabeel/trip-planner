"""Shape checks for every function in CONTRACT.md. Owner: Linda (extend to the 6 required tests)."""
from agent import approve_plan, run_agent
from db import load_preferences, save_plan
from tools import calc_budget, get_weather, make_booking_info, search_places


def _ok(result):
    assert isinstance(result, dict) and result["ok"] is True and "data" in result
    return result["data"]


def test_get_weather():
    assert set(_ok(get_weather("Amman", "2026-12-20"))) == {"temp_c", "condition", "rain_chance"}


def test_search_places():
    assert _ok(search_places("Amman", "food"))[0]["type"] == "food"


def test_search_places_bad_type_fails():
    result = search_places("Amman", "casino")
    assert result["ok"] is False and "error" in result


def test_calc_budget_over_budget():
    data = _ok(calc_budget([{"name": "a", "cost_usd": 80}, {"name": "b", "cost_usd": 40}], 100))
    assert data == {"total_usd": 120.0, "within_budget": False, "difference_usd": -20.0}


def test_make_booking_info():
    assert set(_ok(make_booking_info("Amman Citadel", "Amman"))) == {"link", "steps"}


def test_memory_roundtrip():
    assert _ok(load_preferences("new-user")) == {"likes": [], "dislikes": [], "past_plans": []}
    assert _ok(save_plan("u1", {"city": "Amman", "days": []})) == {"saved": True}


def test_agent_plan_and_approve():
    data = _ok(run_agent("u2", "2 days in Amman, 100 USD"))
    assert data["type"] == "plan"
    approved = _ok(approve_plan("u2", data["plan"]))
    assert approved["saved"] is True and approved["booking"]
