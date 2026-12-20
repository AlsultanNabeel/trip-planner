# agent/ (owner: Mohammed)

## Setup
1. Set `BASE_URL` and `MODEL` in `config.py` to the course LLM (OpenAI-compatible).
2. Set the `LLM_API_KEY` environment variable (the code does not read `.env` by itself).
3. Test offline: `python -m unittest agent.test_agent`

## Flow
Load preferences, ask the model for the next step, run the tool, repeat (max 8 model calls).
The loop ends with `ask_user` (question), `submit_plan` (draft) or an error.
The code, not only the prompt, checks each draft: real places and costs, weather fetched,
indoor places on rainy days, total within budget. Booking and saving happen only in `approve_plan`.

## For Nabeel
The agent imports `get_weather`, `search_places`, `calc_budget`, `make_booking_info` from `tools`,
and `load_preferences`, `save_plan` from `db`. Please export them in each `__init__.py`,
using the parameter names in CONTRACT.md.

## For Linda
- `from agent import run_agent, approve_plan`
- Read `result["data"]["type"]`: `question`, `plan` or `error`. Agent errors arrive with `ok: true`.
- The agent keeps no chat history. After a question, send the original message plus the answer.
- For edits, send the original message plus all changes, and `previous_plan`.
