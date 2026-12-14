# CONTRACT.md

The agreement between the three parts of the Trip Planner Agent. Nobody changes a name, input or output here without telling the whole group.

## Rules

1. Every function returns a dictionary with the same shape:
   - success: `{"ok": true, "data": ...}`
   - failure: `{"ok": false, "error": "short readable message"}`
2. Functions never crash and never invent data. If something fails or finds nothing, they return `ok: false`.
3. Dates are text in the form `YYYY-MM-DD`. Money is a number in USD.
4. Each member works in their own folder and own git branch, and merges by pull request.

## Folders

| Folder | Owner |
|---|---|
| `agent/` | Mohammed |
| `tools/`, `db/` | Nabeel |
| `ui/`, `tests/` | Linda |

## Tools (owner: Nabeel)

The agent reads the description of each tool and decides when to call it.

### get_weather(city, date)
- Description: Returns the weather forecast for a city on a given day.
- Input: `city` (text), `date` (`YYYY-MM-DD`)
- Output data: `{"temp_c": number, "condition": "sunny|rainy|cloudy|...", "rain_chance": number from 0 to 100}`

### search_places(city, type)
- Description: Finds places to visit or eat in a city.
- Input: `city` (text), `type` (`sights|food|museum|outdoor|shopping`)
- Output data: list of `{"name": text, "type": text, "indoor": true|false, "est_cost_usd": number, "map_url": text}`
- Empty result: `ok: false`, error `"no places found"`

### calc_budget(items, budget_usd)
- Description: Adds up the costs of a plan and checks it against the budget.
- Input: `items` (list of `{"name": text, "cost_usd": number}`), `budget_usd` (number)
- Output data: `{"total_usd": number, "within_budget": true|false, "difference_usd": number}`

### make_booking_info(item_name, city)
- Description: Returns a booking link and the steps to book. It does not book anything.
- Input: `item_name` (text), `city` (text)
- Output data: `{"link": text, "steps": [text, ...]}`

## Memory (owner: Nabeel)

### load_preferences(user_id)
- Output data: `{"likes": [text], "dislikes": [text], "past_plans": [text]}` (empty lists for a new user)

### save_plan(user_id, plan)
- Input: `plan` as in the plan format below
- Output data: `{"saved": true}`
- Called only after the user approves.

## Agent (owner: Mohammed)

### run_agent(user_id, user_message, previous_plan=None)
- Description: Runs the agent loop and returns one of three results.
- Output data, one of:
  - `{"type": "question", "text": text}` : the request is unclear or the budget is unrealistic
  - `{"type": "plan", "plan": plan}` : a draft plan waiting for approval
  - `{"type": "error", "text": text}` : something failed; show it to the user
- When the user asks for changes, the UI calls `run_agent` again with the same `user_message` plus the changes, and passes `previous_plan`.

### approve_plan(user_id, plan)
- Calls `save_plan` and `make_booking_info`.
- Output data: `{"saved": true, "booking": [{"item": text, "link": text, "steps": [text]}]}`

## Plan format

```
{
  "city": text,
  "days": [
    {"date": "YYYY-MM-DD", "weather": text, "activities": [{"name": text, "cost_usd": number}]}
  ],
  "total_usd": number,
  "budget_usd": number
}
```

## Limits and errors

- The agent stops after at most 8 steps and returns an `error` result if it has no plan by then.
- On a tool or API failure the agent retries once, then returns a clear message.
- Invalid model output (wrong tool name, broken JSON): one retry, then a clear message.

## Environment variables (names only, values go in `.env`, never in git)

```
LLM_API_KEY=
WEATHER_API_KEY=
PLACES_API_KEY=
```
