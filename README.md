# Trip Planner Agent

AI Agents course final project, Group 1: Mohammed Jarada, Nabeel Alsultan, Linda Abu Rezeq.

The agent plans a trip from a user's request (city, dates, budget, likes), checks weather, places and budget with tools, and shows a draft plan for approval. It does not book anything: after approval it gives a booking link and the steps to book.

## Structure

| Folder | What | Owner |
|---|---|---|
| `agent/` | Agent loop and system prompt (`run_agent`, `approve_plan`) | Mohammed |
| `tools/` | `get_weather`, `search_places`, `calc_budget`, `make_booking_info` | Nabeel |
| `db/` | Memory: `load_preferences`, `save_plan` | Nabeel |
| `ui/` | User interface and approval screen | Linda |
| `tests/` | Tests | Linda |

All interfaces are defined in [CONTRACT.md](CONTRACT.md). The functions in `tools/` and `db/` are stubs that return fake data in the agreed shape, so the agent and UI can be built against them right away.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env           # then fill in the keys
pytest
```

## How we work

- Each member works on their own branch and merges by pull request.
- Nobody changes a name, input or output in CONTRACT.md without telling the group.

## Run

From the repo root, after filling `.env`:

```bash
python -m ui.cli
```

Type your trip (city, dates, budget, likes). The agent may ask a question, then shows a draft plan.
On the approval screen type `yes` to save it and get the booking links and steps, `no` to stop,
or write what to change to get a new plan. Nothing is saved or booked before `yes`.

Tests run offline (the agent and APIs are faked): `pytest`

## Demo video

TODO
