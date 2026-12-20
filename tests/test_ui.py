"""Tests for ui/app.py (tests/, owner: Nabeel).

Streamlit's AppTest runs the page without a browser. The agent is
replaced by fake functions, so these tests need no API key and no internet.
"""
import agent
from streamlit.testing.v1 import AppTest

PLAN = {
    "city": "Istanbul",
    "days": [
        {"date": "2026-12-20", "weather": "sunny",
         "activities": [{"name": "Topkapi Palace", "cost_usd": 30}]},
    ],
    "total_usd": 30,
    "budget_usd": 100,
}
BOOKING = [{"item": "Topkapi Palace", "link": "https://example.com",
            "steps": ["Open the link.", "Buy the ticket."]}]
PLAN_RESULT = {"ok": True, "data": {"type": "plan", "plan": PLAN}}


def fake_agent(monkeypatch, results):
    """Makes agent.run_agent return the given results one by one.

    Returns two lists that record how run_agent and approve_plan were called.
    """
    results = iter(results)
    run_calls, approve_calls = [], []

    def run_agent(user_id, message, previous_plan=None):
        run_calls.append((message, previous_plan))
        return next(results)

    def approve_plan(user_id, plan):
        approve_calls.append(plan)
        return {"ok": True, "data": {"saved": True, "booking": BOOKING}}

    monkeypatch.setattr(agent, "run_agent", run_agent)
    monkeypatch.setattr(agent, "approve_plan", approve_plan)
    return run_calls, approve_calls


def start(trip):
    """Opens the page, types the trip and presses Plan my trip."""
    page = AppTest.from_file("../ui/app.py").run()
    page.text_input[0].input(trip)
    page.button[0].click().run()
    return page


def click(page, label):
    """Presses the button with this label."""
    next(b for b in page.button if b.label == label).click().run()


def all_text(page):
    return " ".join(m.value for m in page.markdown)


def test_plan_is_shown_on_approval_screen(monkeypatch):
    fake_agent(monkeypatch, [PLAN_RESULT])
    page = start("Istanbul, 2026-12-20, $100")
    assert page.warning[0].value == "Draft plan, not saved yet"
    text = all_text(page)
    assert "Trip to Istanbul" in text
    assert "Topkapi Palace: $30" in text
    assert "Total: $30" in text


def test_yes_saves_and_shows_booking(monkeypatch):
    _, approve_calls = fake_agent(monkeypatch, [PLAN_RESULT])
    page = start("Istanbul, 2026-12-20, $100")
    click(page, "Yes, save it")
    assert approve_calls == [PLAN]
    assert "Plan saved" in page.success[0].value
    assert "1. Open the link." in all_text(page)


def test_no_saves_nothing(monkeypatch):
    _, approve_calls = fake_agent(monkeypatch, [PLAN_RESULT])
    page = start("Istanbul, 2026-12-20, $100")
    click(page, "No")
    assert approve_calls == []  # human in the loop: no approval, no save
    assert page.info[0].value == "OK, nothing was saved."


def test_question_sends_message_plus_answer(monkeypatch):
    question = {"ok": True, "data": {"type": "question", "text": "What is your budget?"}}
    run_calls, _ = fake_agent(monkeypatch, [question, PLAN_RESULT])
    page = start("Istanbul")
    assert page.info[0].value == "What is your budget?"
    page.text_input[0].input("$100")
    click(page, "Send")
    assert run_calls[1] == ("Istanbul\n$100", None)


def test_changes_send_previous_plan(monkeypatch):
    run_calls, approve_calls = fake_agent(monkeypatch, [PLAN_RESULT, PLAN_RESULT])
    page = start("Istanbul, $100")
    page.text_input[0].input("add a museum")
    click(page, "Ask for changes")
    assert run_calls[1] == ("Istanbul, $100\nChanges: add a museum", PLAN)
    assert approve_calls == []


def test_agent_error_is_shown(monkeypatch):
    error = {"ok": True, "data": {"type": "error", "text": "Weather service is down."}}
    _, approve_calls = fake_agent(monkeypatch, [error])
    page = start("Istanbul")
    assert page.error[0].value == "Weather service is down."
    assert approve_calls == []


def test_start_over_goes_back_to_first_screen(monkeypatch):
    fake_agent(monkeypatch, [PLAN_RESULT])
    page = start("Istanbul")
    click(page, "Start over")
    assert page.button[0].label == "Plan my trip"
