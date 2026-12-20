# Trip Planner Agent

AI Agents course final project, Group 1: Mohammed Jarada, Nabeel Alsultan.

The agent plans a trip from a user's request (city, dates, budget, likes). It checks weather, places and budget with tools, and shows a draft plan for approval. It does not book anything: after approval it saves the plan and gives a booking link and the steps to book.

## Who did what

| Member | Part | Folders |
|---|---|---|
| Mohammed Jarada | Agent loop, system prompt, plan checks (`run_agent`, `approve_plan`) | `agent/` |
| Nabeel Alsultan | Tools: weather, places, budget, booking info | `tools/` |
| Nabeel Alsultan | Memory: preferences and saved plans (SQLite) | `db/` |
| Nabeel Alsultan | User interface and approval screen | `ui/` |
| Nabeel Alsultan | Tests | `tests/`, plus tests in `tools/` and `db/` |

All interfaces between the parts are defined in [CONTRACT.md](CONTRACT.md).

We used Claude AI as an assistant while writing and reviewing the code and this documentation.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env           # then fill in the keys
```

`.env` needs two keys (only the names are in `.env.example`):

- `LLM_API_KEY`: key for the LLM (any OpenAI-compatible API; the address and model are set in `agent/config.py`).
- `PLACES_API_KEY`: free key from Geoapify.

The weather uses Open-Meteo, which needs no key.

## Run

From the repo root:

```bash
streamlit run ui/app.py
```

A chat page opens in the browser, and the whole conversation stays on screen. Type your trip (city, dates, budget, likes).
The agent may ask a question, then shows a draft plan. Under the plan press **Yes, save it** to save it and get the
booking links and steps, **No** to stop, or write what to change in the chat to get a new plan. Nothing is saved or booked before Yes.

## Tests

```bash
pytest
```

The tests run offline: network calls and the agent are faked.

## Architecture

```mermaid
flowchart TD
    U[User] -->|trip request| UI[ui/app.py, Streamlit chat page]
    UI -->|run_agent| A[agent/ loop, max 8 steps]
    A <-->|chat + tool calls| LLM[LLM, OpenAI-compatible API]
    A --> T1[get_weather] --> OM[(Open-Meteo)]
    A --> T2[search_places] --> GA[(Geoapify Places)]
    A --> T3[calc_budget]
    A --> M1[load_preferences] --> DB[(SQLite db/trips.db)]
    A -->|question / plan / error| UI
    UI -->|approval screen| U
    U -->|yes| UI
    UI -->|approve_plan| A
    A --> T4[make_booking_info]
    A --> M2[save_plan] --> DB
```

Request steps:

1. The UI sends the user's message to `run_agent`.
2. The agent loads the user's preferences from memory.
3. The LLM decides which tool to call next (weather, places, budget). The agent runs it and gives the result back to the LLM. This repeats, at most 8 times.
4. The agent ends with a question, a draft plan, or an error. A draft plan is checked by code: real places from `search_places`, weather fetched for each day, indoor places on rainy days, total within budget.
5. The UI shows the plan on the approval screen. Only after Yes, `approve_plan` makes the booking info and saves the plan.

## Technologies and data

- Python 3, Streamlit (browser page), `requests`, `python-dotenv`, `pytest`, SQLite (built into Python).
- LLM: any OpenAI-compatible chat API with tool calling.
- Weather: Open-Meteo forecast and geocoding API (free, no key, next 16 days only).
- Places: Geoapify Places API. It has no prices, so `est_cost_usd` is a typical cost per type of place.
- Booking info: links to Google Flights, Booking.com, Google Maps or GetYourGuide, chosen by the item name.

## Design decisions

1. **Human in the loop before anything is saved.** The agent only drafts. Saving and booking info happen in `approve_plan`, which the UI calls only after the user presses Yes. The agent never books or pays.
2. **One shape for every function.** Every tool and memory function returns `{"ok": true, "data": ...}` or `{"ok": false, "error": ...}` and never crashes (see CONTRACT.md). This let the parts be built in parallel and lets the agent handle failures the same way everywhere.
3. **Code checks the plan, not only the prompt.** The LLM can make mistakes, so the agent checks every draft against real tool results (places really found, weather fetched, rain rule, budget) and asks the LLM to fix it if a check fails.

## Test results

Unit tests: run `pytest` (34 tests, all passing). The cases below are end-to-end runs with real keys.

| # | Input | Expected | Actual | Evidence |
|---|---|---|---|---|
| 1 | "Istanbul, 2 days from (a date within 2 weeks), $300, I like museums" | Draft plan with real places, weather per day, total within $300 | TODO | TODO |
| 2 | Same as 1, then press Yes | Plan saved, booking link and steps for each item, nothing booked | TODO | TODO |
| 3 | Same as 1, then "add a food place on day 2" | New plan that keeps the trip and adds a food place | TODO | TODO |
| 4 | "I want to travel" | Agent asks for city, dates and budget | TODO | TODO |
| 5 | A city and dates where rain is forecast | Only indoor places on the rainy day | TODO | TODO |
| 6 | "Paris, 3 days, $5" | Agent asks about the budget or says it is too low | TODO | TODO |
| 7 (failure) | "Trip to Xqzvbn next week, $200" (city does not exist) | Clear message that the city was not found, no plan | TODO | TODO |
| 8 (failure) | Run without `PLACES_API_KEY` in `.env` | Clear message that places could not be loaded, no plan | TODO | TODO |
| 9 (failure) | "Istanbul in 2 months, $300" (beyond the forecast) | Clear message that weather is only available for the next 16 days | TODO | TODO |

## Limitations

- Weather is only available for the next 16 days, so trips further ahead cannot be planned.
- Place costs are typical estimates per type, not real prices.
- The agent does not book or pay; the user books on the linked sites.
- The agent keeps no chat history: the UI sends the original message plus answers and changes each time.
- At most 8 LLM steps per request; long or complex trips may stop with an error.
- Simple browser page for one demo user, no accounts.

## How we work

- Each member works on their own branch and merges by pull request.
- Nobody changes a name, input or output in CONTRACT.md without telling the group.

## Demo video

TODO
