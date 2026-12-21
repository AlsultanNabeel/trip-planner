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

Note: the user interface and tests (`ui/`, `tests/`) were assigned to Linda Abu Rezeq, who did not submit her work. Nabeel built them with help from Claude AI.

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

Unit tests: run `pytest` (35 tests, all passing, offline).

The cases below are real runs in the browser chat with real keys, on 2026-12-20. Screenshots are in [docs/screenshots](docs/screenshots).

| # | Type | Input | Expected | Actual | Evidence |
|---|---|---|---|---|---|
| 1 | Success | "Plan a 2-day trip to Sharm El Sheikh starting tomorrow, budget $500. I like beaches and seafood." | The agent finds beaches and seafood places and suggests a trip | The agent replied with a 2-day outline: a beach and seafood restaurants from the search results, and asked to confirm | [test1-outline.png](docs/screenshots/test1-outline.png) |
| 2 | Success (change) | "Yes, replace it. Use only the exact place names from the search results." | A new draft plan with real places, weather per day and a total within budget | Draft plan with 12 real places over 2 days, cloudy weather, total $150 of $500, and the Yes / No approval buttons | [test2-draft-plan.png](docs/screenshots/test2-draft-plan.png) |
| 3 | Success (approval) | Pressed "Yes, save it" | Plan saved, booking link and steps for each place, nothing booked | "Plan saved. The agent books nothing." with a booking link and steps for every place | [test3-saved-1.png](docs/screenshots/test3-saved-1.png), [test3-saved-2.png](docs/screenshots/test3-saved-2.png) |
| 4 | Failure | "Plan a 2-day trip to Sharm El Sheikh starting tomorrow, budget $500." | If a tool finds nothing, a clear message and no made-up plan | "Error: search_places failed: no places found". The app kept running and invented nothing | [test4-no-places.png](docs/screenshots/test4-no-places.png) |
| 5 | Failure (guard) | "Yes, finalize this plan." for a plan with a place not from the search | The agent refuses a place that did not come from search_places | The agent refused "Outdoor Activity at Halla" because it was not in the search results, and offered to replace it | [test5-made-up-place.png](docs/screenshots/test5-made-up-place.png) |
| 6 | Missing data | An image file name instead of a trip request | The agent asks for the missing city, dates and budget | The agent asked for the city, dates and budget in text | [test6-missing-data.png](docs/screenshots/test6-missing-data.png) |

## Limitations

- Weather is only available for the next 16 days, so trips further ahead cannot be planned.
- Place costs are typical estimates per type, not real prices.
- The agent does not book or pay; the user books on the linked sites.
- The agent keeps no chat history: the UI sends the original message plus answers and changes each time.
- At most 8 LLM steps per request; long or complex trips may stop with an error.
- If one place search finds nothing (test 4), the agent stops with an error instead of trying another type.
- Simple browser page for one demo user, no accounts.

## How we work

- Each member works on their own branch and merges by pull request.
- Nobody changes a name, input or output in CONTRACT.md without telling the group.

## Demo video

[Watch the demo video](https://drive.google.com/file/d/1a8kcg39iKOoB7pO33iXNCMmgXTZ80mTf/view?usp=drivesdk)
