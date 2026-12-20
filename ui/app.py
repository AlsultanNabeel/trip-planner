"""Browser chat interface for the Trip Planner Agent (ui/, owner: Nabeel).

Run from the repo root:  streamlit run ui/app.py

Flow:
1. The user writes a trip request (city, dates, budget, likes) in the chat.
2. The agent answers with a question, a draft plan, or an error.
   Every message stays on screen, like a chat.
3. Under a draft plan there is an approval step. Nothing is saved or
   booked until the user presses Yes (human in the loop). To change the
   plan, the user just writes the changes in the chat.
"""
import sys
from pathlib import Path

# Streamlit runs this file directly, so add the repo root to find agent/.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import streamlit as st  # noqa: E402
from dotenv import load_dotenv  # noqa: E402

load_dotenv()  # the agent reads LLM_API_KEY from the environment

import agent  # noqa: E402  (must come after load_dotenv)

USER_ID = "demo-user"
state = st.session_state  # remembers values between clicks


def format_plan(plan):
    """Turns a plan (see CONTRACT.md) into Markdown text."""
    lines = [f"### Trip to {plan['city']}"]
    for day in plan["days"]:
        lines.append(f"**{day['date']}** ({day['weather']})")
        for activity in day["activities"]:
            lines.append(f"- {activity['name']}: ${activity['cost_usd']}")
    lines.append(f"**Total: ${plan['total_usd']}** (budget: ${plan['budget_usd']})")
    return "\n\n".join(lines)


def format_booking(booking):
    """Turns the booking list from approve_plan into Markdown text."""
    lines = []
    for item in booking:
        lines.append(f"**{item['item']}**: [booking link]({item['link']})")
        for number, step in enumerate(item["steps"], start=1):
            lines.append(f"{number}. {step}")
    return "\n\n".join(lines)


def add(role, text):
    """Adds one message to the chat history."""
    state.chat.append({"role": role, "text": text})


def send(text):
    """Sends what the user wrote to the agent and adds the answer to the chat."""
    add("user", text)
    # The agent keeps no history, so we always send the whole request so far.
    if state.plan:  # the user wants changes to the draft plan
        message, previous_plan = state.message + "\nChanges: " + text, state.plan
    elif state.message:  # the user answers the agent's question
        message, previous_plan = state.message + "\n" + text, None
    else:  # a new trip
        message, previous_plan = text, None

    result = agent.run_agent(USER_ID, message, previous_plan)
    answer = result["data"] if result["ok"] else {"type": "error", "text": result["error"]}
    state.message, state.plan = message, None

    if answer["type"] == "plan":
        state.plan = answer["plan"]
        add("assistant", "Draft plan, not saved yet:\n\n" + format_plan(answer["plan"]))
    elif answer["type"] == "question":
        add("assistant", answer["text"])
    else:  # "error": the next message starts a new trip
        state.message = ""
        add("assistant", "Error: " + answer["text"])


def approve():
    """Called only after the user presses Yes: saves the plan, gets booking info."""
    result = agent.approve_plan(USER_ID, state.plan)
    if result["ok"]:
        add("assistant", "Plan saved. The agent books nothing. To book, follow these steps:\n\n"
            + format_booking(result["data"]["booking"]))
    else:
        add("assistant", "Error: " + result["error"])
    state.plan, state.message = None, ""  # the next message starts a new trip


def cancel():
    """Called when the user presses No: nothing is saved."""
    add("assistant", "OK, nothing was saved.")
    state.plan, state.message = None, ""


st.title("Trip Planner Agent")

if "chat" not in state:  # first visit
    state.chat, state.message, state.plan = [], "", None

for item in state.chat:
    with st.chat_message(item["role"]):
        st.markdown(item["text"])

if state.plan:  # the approval step
    st.caption("Save this plan? Or write what to change below.")
    if st.button("Yes, save it"):
        approve()
        st.rerun()
    if st.button("No"):
        cancel()
        st.rerun()

text = st.chat_input("Write your trip (city, dates, budget, likes), an answer, or changes")
if text:
    send(text)
    st.rerun()
