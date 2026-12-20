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
QUESTION = {"ok": True, "data": {"type": "question", "text": "What is your budget?"}}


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


def open_page():
    return AppTest.from_file("../ui/app.py").run()


def write(page, text):
    """Types a message in the chat box and sends it."""
    page.chat_input[0].set_value(text).run()


def click(page, label):
    """Presses the button with this label."""
    next(b for b in page.button if b.label == label).click().run()


def chat(page):
    """The chat as a list of (role, text)."""
    return [(m.name, " ".join(md.value for md in m.markdown)) for m in page.chat_message]


def test_plan_is_shown_with_approval_buttons(monkeypatch):
    fake_agent(monkeypatch, [PLAN_RESULT])
    page = open_page()
    write(page, "Istanbul, 2026-12-20, $100")
    messages = chat(page)
    assert messages[0] == ("user", "Istanbul, 2026-12-20, $100")
    assert "Draft plan, not saved yet" in messages[1][1]
    assert "Topkapi Palace: $30" in messages[1][1]
    assert [b.label for b in page.button] == ["Yes, save it", "No"]


def test_whole_conversation_stays_on_screen(monkeypatch):
    run_calls, _ = fake_agent(monkeypatch, [QUESTION, PLAN_RESULT])
    page = open_page()
    write(page, "Istanbul")
    write(page, "$100")
    roles = [role for role, _ in chat(page)]
    assert roles == ["user", "assistant", "user", "assistant"]
    assert chat(page)[1] == ("assistant", "What is your budget?")
    assert run_calls[1] == ("Istanbul\n$100", None)  # old message plus the answer


def test_yes_saves_and_shows_booking(monkeypatch):
    _, approve_calls = fake_agent(monkeypatch, [PLAN_RESULT])
    page = open_page()
    write(page, "Istanbul, $100")
    click(page, "Yes, save it")
    assert approve_calls == [PLAN]
    assert "1. Open the link." in chat(page)[-1][1]
    assert len(page.button) == 0  # the approval step is gone


def test_no_saves_nothing(monkeypatch):
    _, approve_calls = fake_agent(monkeypatch, [PLAN_RESULT])
    page = open_page()
    write(page, "Istanbul, $100")
    click(page, "No")
    assert approve_calls == []  # human in the loop: no approval, no save
    assert chat(page)[-1] == ("assistant", "OK, nothing was saved.")


def test_changes_send_previous_plan(monkeypatch):
    run_calls, approve_calls = fake_agent(monkeypatch, [PLAN_RESULT, PLAN_RESULT])
    page = open_page()
    write(page, "Istanbul, $100")
    write(page, "add a museum")
    assert run_calls[1] == ("Istanbul, $100\nChanges: add a museum", PLAN)
    assert approve_calls == []
    assert len(chat(page)) == 4


def test_agent_error_is_shown(monkeypatch):
    error = {"ok": True, "data": {"type": "error", "text": "Weather service is down."}}
    _, approve_calls = fake_agent(monkeypatch, [error])
    page = open_page()
    write(page, "Istanbul")
    assert chat(page)[-1] == ("assistant", "Error: Weather service is down.")
    assert approve_calls == []


def test_new_trip_after_saving(monkeypatch):
    run_calls, _ = fake_agent(monkeypatch, [PLAN_RESULT, QUESTION])
    page = open_page()
    write(page, "Istanbul, $100")
    click(page, "Yes, save it")
    write(page, "Paris")
    assert run_calls[1] == ("Paris", None)  # a new trip starts fresh
