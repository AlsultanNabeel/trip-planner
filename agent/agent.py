"""Agent loop. Owner: Mohammed. STUB: returns a fixed draft plan."""
from db import save_plan
from tools import make_booking_info

MAX_STEPS = 8


def run_agent(user_id: str, user_message: str, previous_plan: dict | None = None) -> dict:
    """Runs the agent loop and returns one of three results.

    Output data, one of:
      {"type": "question", "text": text}
      {"type": "plan", "plan": plan}
      {"type": "error", "text": text}
    """
    if not user_message or not user_message.strip():
        return {"ok": True, "data": {"type": "question", "text": "Where and when do you want to travel, and what is your budget?"}}
    # TODO(Mohammed): real loop with the LLM (LLM_API_KEY), tools and MAX_STEPS.
    plan = {
        "city": "Amman",
        "days": [
            {
                "date": "2026-12-20",
                "weather": "sunny",
                "activities": [
                    {"name": "Amman Citadel", "cost_usd": 5},
                    {"name": "Lunch downtown", "cost_usd": 10},
                ],
            }
        ],
        "total_usd": 15,
        "budget_usd": 100,
    }
    return {"ok": True, "data": {"type": "plan", "plan": plan}}


def approve_plan(user_id: str, plan: dict) -> dict:
    """Calls save_plan and make_booking_info.

    Output data: {"saved": true, "booking": [{"item": text, "link": text, "steps": [text]}]}
    """
    saved = save_plan(user_id, plan)
    if not saved["ok"]:
        return saved
    booking = []
    for day in plan.get("days", []):
        for activity in day.get("activities", []):
            info = make_booking_info(activity["name"], plan.get("city", ""))
            if info["ok"]:
                booking.append({"item": activity["name"], **info["data"]})
    return {"ok": True, "data": {"saved": True, "booking": booking}}
