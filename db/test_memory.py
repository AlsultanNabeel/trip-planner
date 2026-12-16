"""Tests for the SQLite memory. Owner: Nabeel."""
import pytest

from db import memory

PLAN = {
    "city": "Istanbul",
    "days": [{"date": "2026-12-21", "weather": "rainy", "activities": []},
             {"date": "2026-12-20", "weather": "sunny", "activities": [{"name": "Hagia Sophia", "cost_usd": 0}]}],
    "total_usd": 450,
    "budget_usd": 500,
}


@pytest.fixture(autouse=True)
def temp_db(tmp_path, monkeypatch):
    monkeypatch.setenv("TRIP_DB_PATH", str(tmp_path / "test.db"))


def test_new_user_has_empty_lists():
    assert memory.load_preferences("u1") == {"ok": True, "data": {"likes": [], "dislikes": [], "past_plans": []}}


def test_saved_plan_survives_and_is_listed():
    assert memory.save_plan("u1", PLAN) == {"ok": True, "data": {"saved": True}}
    assert memory.load_preferences("u1")["data"]["past_plans"] == ["Istanbul, 2026-12-20 to 2026-12-21, $450"]
    assert memory.load_preferences("u2")["data"]["past_plans"] == []


def test_preferences_merge_without_duplicates():
    memory.save_preferences("u1", likes=["museums", "food"])
    memory.save_preferences("u1", likes=["food", "parks"], dislikes=["clubs"])
    data = memory.load_preferences("u1")["data"]
    assert data["likes"] == ["museums", "food", "parks"]
    assert data["dislikes"] == ["clubs"]


def test_bad_input():
    assert memory.load_preferences("")["ok"] is False
    assert memory.save_plan("u1", "not a plan")["ok"] is False
    assert memory.save_plan("u1", {"days": []})["error"] == "plan needs a city and a list of days"
    assert memory.save_preferences("u1", likes="food")["ok"] is False


def test_unwritable_db_does_not_crash(monkeypatch, tmp_path):
    monkeypatch.setenv("TRIP_DB_PATH", str(tmp_path / "missing-dir" / "x.db"))
    assert memory.load_preferences("u1") == {"ok": False, "error": "could not read the memory database"}
    assert memory.save_plan("u1", PLAN)["ok"] is False
