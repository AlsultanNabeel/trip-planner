"""Tests for ui/cli.py (tests/, owner: Nabeel).

The agent is replaced by fake functions, so these tests need no API key
and no internet.
"""
from ui import cli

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


def fake_input(monkeypatch, answers):
    """Makes input() return the given answers one by one."""
    answers = iter(answers)
    monkeypatch.setattr("builtins.input", lambda prompt="": next(answers))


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

    monkeypatch.setattr(cli.agent, "run_agent", run_agent, raising=False)
    monkeypatch.setattr(cli.agent, "approve_plan", approve_plan, raising=False)
    return run_calls, approve_calls


def plan_result():
    return {"ok": True, "data": {"type": "plan", "plan": PLAN}}


def test_format_plan_shows_days_and_total():
    text = cli.format_plan(PLAN)
    assert "Trip to Istanbul" in text
    assert "2026-12-20  (sunny)" in text
    assert "Topkapi Palace: $30" in text
    assert "Total: $30  (budget: $100)" in text


def test_format_booking_numbers_the_steps():
    text = cli.format_booking(BOOKING)
    assert "Link: https://example.com" in text
    assert "1. Open the link." in text
    assert "2. Buy the ticket." in text


def test_yes_saves_and_shows_booking(monkeypatch, capsys):
    fake_input(monkeypatch, ["Istanbul, 2026-12-20, $100", "yes"])
    _, approve_calls = fake_agent(monkeypatch, [plan_result()])
    cli.main()
    assert approve_calls == [PLAN]
    assert "1. Open the link." in capsys.readouterr().out


def test_no_saves_nothing(monkeypatch, capsys):
    fake_input(monkeypatch, ["Istanbul, 2026-12-20, $100", "no"])
    _, approve_calls = fake_agent(monkeypatch, [plan_result()])
    cli.main()
    assert approve_calls == []  # human in the loop: no approval, no save
    assert "nothing was saved" in capsys.readouterr().out


def test_question_sends_message_plus_answer(monkeypatch):
    fake_input(monkeypatch, ["Istanbul", "$100", "no"])
    question = {"ok": True, "data": {"type": "question", "text": "What is your budget?"}}
    run_calls, _ = fake_agent(monkeypatch, [question, plan_result()])
    cli.main()
    assert run_calls[1] == ("Istanbul\n$100", None)


def test_changes_send_previous_plan(monkeypatch):
    fake_input(monkeypatch, ["Istanbul, $100", "add a museum", "yes"])
    run_calls, approve_calls = fake_agent(monkeypatch, [plan_result(), plan_result()])
    cli.main()
    assert run_calls[1] == ("Istanbul, $100\nChanges: add a museum", PLAN)
    assert len(approve_calls) == 1


def test_agent_error_is_shown(monkeypatch, capsys):
    fake_input(monkeypatch, ["Istanbul"])
    error = {"ok": True, "data": {"type": "error", "text": "Weather service is down."}}
    _, approve_calls = fake_agent(monkeypatch, [error])
    cli.main()
    assert "Error: Weather service is down." in capsys.readouterr().out
    assert approve_calls == []
