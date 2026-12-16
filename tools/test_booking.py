"""Tests for make_booking_info. Owner: Nabeel."""
from tools import make_booking_info


def link(item, city="Istanbul"):
    return make_booking_info(item, city)["data"]["link"]


def test_links_by_kind():
    assert link("Hilton Hotel").startswith("https://www.booking.com/searchresults.html?ss=Hilton+Hotel+Istanbul")
    assert link("Flight").startswith("https://www.google.com/travel/flights?q=Flights+to+Istanbul")
    assert link("Dinner at Hamdi Restaurant").startswith("https://www.google.com/maps/search/")
    assert link("Bosphorus cruise").startswith("https://www.getyourguide.com/s/?q=Bosphorus+cruise+Istanbul")
    assert link("Hotels near Taksim").startswith("https://www.booking.com/")
    assert link("Grand Bazaar").startswith("https://www.google.com/maps/search/")


def test_steps_never_book_or_pay():
    result = make_booking_info("Topkapi Palace", "Istanbul")
    assert result["ok"] is True
    steps = result["data"]["steps"]
    assert len(steps) >= 3 and all(isinstance(s, str) for s in steps)
    assert steps[-1] == "The agent does not book or pay. You book and pay on the site yourself."


def test_missing_input():
    assert make_booking_info("", "Istanbul")["ok"] is False
    assert make_booking_info("Hotel", "  ")["ok"] is False
