"""Booking info tool. Owner: Nabeel. It never books anything. STUB."""
from urllib.parse import quote_plus


def make_booking_info(item_name: str, city: str) -> dict:
    """Returns a booking link and the steps to book. It does not book anything.

    Input: item_name (text), city (text).
    Output data: {"link": text, "steps": [text, ...]}
    """
    if not item_name or not city:
        return {"ok": False, "error": "item_name and city are required"}
    # TODO(Nabeel): pick real booking sources per item type.
    return {
        "ok": True,
        "data": {
            "link": "https://www.google.com/search?q=" + quote_plus(f"book {item_name} {city}"),
            "steps": [
                "Open the link.",
                f"Choose the official site for {item_name}.",
                "Pick your date and number of people.",
                "Pay and save the confirmation.",
            ],
        },
    }
