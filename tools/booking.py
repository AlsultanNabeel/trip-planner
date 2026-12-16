"""Booking info tool. Owner: Nabeel. It never books or pays anything: the user does that on the site."""
import re
from urllib.parse import quote_plus

NO_BOOKING_STEP = "The agent does not book or pay. You book and pay on the site yourself."

# (kind, words in item_name that pick it, link builder, steps). First match wins.
KINDS = [
    ("flight", ("flight", "airline", "plane"),
     lambda item, city: "https://www.google.com/travel/flights?q=" + quote_plus(f"Flights to {city}"),
     ["Open the link to compare flights on Google Flights.",
      "Enter your departure city and travel dates.",
      "Pick a flight and continue to the airline's own site."]),
    ("stay", ("hotel", "hostel", "resort", "apartment", "inn", "stay", "accommodation", "airbnb"),
     lambda item, city: "https://www.booking.com/searchresults.html?ss=" + quote_plus(f"{item} {city}"),
     ["Open the link to search on Booking.com.",
      "Enter your check-in and check-out dates and number of guests.",
      "Pick the place, check the cancellation policy and reserve it."]),
    ("food", ("restaurant", "cafe", "café", "bistro", "diner", "dinner", "lunch", "breakfast", "brunch"),
     lambda item, city: "https://www.google.com/maps/search/?api=1&query=" + quote_plus(f"{item} {city}"),
     ["Open the link to find the restaurant on Google Maps.",
      "Use its Reserve button or call the number shown.",
      "Pick your date, time and number of people."]),
    ("activity", ("tour", "ticket", "museum", "show", "cruise", "excursion", "trip", "class", "palace", "tower"),
     lambda item, city: "https://www.getyourguide.com/s/?q=" + quote_plus(f"{item} {city}"),
     ["Open the link to find tickets on GetYourGuide.",
      "Check the official site too, it is often cheaper.",
      "Pick your date and number of people and buy the ticket."]),
]
DEFAULT_LINK = lambda item, city: "https://www.google.com/maps/search/?api=1&query=" + quote_plus(f"{item} {city}")
DEFAULT_STEPS = ["Open the link to find the place on Google Maps.",
                 "Check its opening hours and whether you need to book ahead.",
                 "If it needs a ticket, use its website from Google Maps."]


def make_booking_info(item_name: str, city: str) -> dict:
    """Returns a booking link and the steps to book. It does not book anything.

    Input: item_name (text), city (text).
    Output data: {"link": text, "steps": [text, ...]}
    """
    if not item_name or not city or not str(item_name).strip() or not str(city).strip():
        return {"ok": False, "error": "item_name and city are required"}
    item, city = str(item_name).strip(), str(city).strip()
    tokens = set(re.findall(r"\w+", item.lower()))
    for _kind, words, link, steps in KINDS:
        if any(word in tokens or word + "s" in tokens for word in words):
            return {"ok": True, "data": {"link": link(item, city), "steps": steps + [NO_BOOKING_STEP]}}
    return {"ok": True, "data": {"link": DEFAULT_LINK(item, city), "steps": DEFAULT_STEPS + [NO_BOOKING_STEP]}}
