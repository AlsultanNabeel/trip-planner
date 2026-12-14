"""Memory (user preferences and saved plans). Owner: Nabeel. STUB: in-memory only."""

_PREFS: dict = {}
_PLANS: dict = {}


def load_preferences(user_id: str) -> dict:
    """Output data: {"likes": [text], "dislikes": [text], "past_plans": [text]} (empty lists for a new user)."""
    if not user_id:
        return {"ok": False, "error": "user_id is required"}
    # TODO(Nabeel): read from a real database (e.g. SQLite).
    prefs = _PREFS.get(user_id, {"likes": [], "dislikes": []})
    past = [p.get("city", "") for p in _PLANS.get(user_id, [])]
    return {"ok": True, "data": {"likes": prefs["likes"], "dislikes": prefs["dislikes"], "past_plans": past}}


def save_plan(user_id: str, plan: dict) -> dict:
    """Saves an approved plan. Called only after the user approves. Output data: {"saved": true}."""
    if not user_id or not isinstance(plan, dict):
        return {"ok": False, "error": "user_id and plan are required"}
    # TODO(Nabeel): write to a real database.
    _PLANS.setdefault(user_id, []).append(plan)
    return {"ok": True, "data": {"saved": True}}
