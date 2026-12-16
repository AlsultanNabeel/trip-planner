"""Memory (user preferences and saved plans). Owner: Nabeel.

Stored in a small SQLite file, db/trips.db by default (not in git).
Set TRIP_DB_PATH in .env to use another file.
"""
import json
import os
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

DEFAULT_DB_PATH = Path(__file__).with_name("trips.db")

_SCHEMA = """
CREATE TABLE IF NOT EXISTS preferences (
    user_id TEXT PRIMARY KEY,
    likes TEXT NOT NULL DEFAULT '[]',
    dislikes TEXT NOT NULL DEFAULT '[]'
);
CREATE TABLE IF NOT EXISTS plans (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id TEXT NOT NULL,
    plan TEXT NOT NULL,
    saved_at TEXT NOT NULL
);
"""


def _connect():
    conn = sqlite3.connect(os.getenv("TRIP_DB_PATH") or DEFAULT_DB_PATH)
    conn.executescript(_SCHEMA)
    return conn


def _summary(plan: dict) -> str:
    """One line per past plan, e.g. "Istanbul, 2026-12-20 to 2026-12-22, $450"."""
    text = str(plan.get("city", ""))
    dates = [d.get("date") for d in plan.get("days", []) if isinstance(d, dict) and d.get("date")]
    if dates:
        text += f", {min(dates)} to {max(dates)}"
    if isinstance(plan.get("total_usd"), (int, float)):
        text += f", ${plan['total_usd']:g}"
    return text


def load_preferences(user_id: str) -> dict:
    """Output data: {"likes": [text], "dislikes": [text], "past_plans": [text]} (empty lists for a new user)."""
    if not user_id:
        return {"ok": False, "error": "user_id is required"}
    try:
        with _connect() as conn:
            row = conn.execute("SELECT likes, dislikes FROM preferences WHERE user_id = ?", (user_id,)).fetchone()
            plans = conn.execute("SELECT plan FROM plans WHERE user_id = ? ORDER BY id", (user_id,)).fetchall()
        likes, dislikes = (json.loads(row[0]), json.loads(row[1])) if row else ([], [])
        past = [_summary(json.loads(p[0])) for p in plans]
    except (sqlite3.Error, ValueError, OSError):
        return {"ok": False, "error": "could not read the memory database"}
    return {"ok": True, "data": {"likes": likes, "dislikes": dislikes, "past_plans": past}}


def save_preferences(user_id: str, likes=None, dislikes=None) -> dict:
    """Extra helper (not in the contract yet): adds likes/dislikes for a user. Output data: {"saved": true}."""
    if not user_id:
        return {"ok": False, "error": "user_id is required"}
    if not all(isinstance(x, (list, type(None))) for x in (likes, dislikes)):
        return {"ok": False, "error": "likes and dislikes must be lists"}
    current = load_preferences(user_id)
    if not current["ok"]:
        return current
    merged = {}
    for field, new in (("likes", likes), ("dislikes", dislikes)):
        merged[field] = list(current["data"][field])
        for item in new or []:
            item = str(item).strip()
            if item and item not in merged[field]:
                merged[field].append(item)
    try:
        with _connect() as conn:
            conn.execute(
                "INSERT INTO preferences (user_id, likes, dislikes) VALUES (?, ?, ?) "
                "ON CONFLICT(user_id) DO UPDATE SET likes = excluded.likes, dislikes = excluded.dislikes",
                (user_id, json.dumps(merged["likes"]), json.dumps(merged["dislikes"])),
            )
    except (sqlite3.Error, OSError):
        return {"ok": False, "error": "could not write to the memory database"}
    return {"ok": True, "data": {"saved": True}}


def save_plan(user_id: str, plan: dict) -> dict:
    """Saves an approved plan. Called only after the user approves. Output data: {"saved": true}."""
    if not user_id or not isinstance(plan, dict):
        return {"ok": False, "error": "user_id and plan are required"}
    if not plan.get("city") or not isinstance(plan.get("days"), list):
        return {"ok": False, "error": "plan needs a city and a list of days"}
    try:
        text = json.dumps(plan)
        with _connect() as conn:
            conn.execute(
                "INSERT INTO plans (user_id, plan, saved_at) VALUES (?, ?, ?)",
                (user_id, text, datetime.now(timezone.utc).isoformat(timespec="seconds")),
            )
    except (TypeError, ValueError):
        return {"ok": False, "error": "plan could not be saved as JSON"}
    except (sqlite3.Error, OSError):
        return {"ok": False, "error": "could not write to the memory database"}
    return {"ok": True, "data": {"saved": True}}
