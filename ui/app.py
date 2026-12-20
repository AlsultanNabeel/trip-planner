"""Browser interface for the Trip Planner Agent (ui/, owner: Nabeel).

Run from the repo root:  streamlit run ui/app.py

Flow:
1. The user writes a trip request (city, dates, budget, likes).
2. The agent answers with a question, a draft plan, or an error.
3. A draft plan is shown on the approval screen. Nothing is saved or
   booked until the user presses Yes (human in the loop).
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


def ask_agent(message, previous_plan=None):
    """Sends the message to the agent and keeps its answer in the session."""
    state.message = message
    result = agent.run_agent(USER_ID, message, previous_plan)
    if result["ok"]:
        state.answer = result["data"]
    else:
        state.answer = {"type": "error", "text": result["error"]}


def approve(plan):
    """Called only after the user presses Yes: saves the plan, gets booking info."""
    result = agent.approve_plan(USER_ID, plan)
    if result["ok"]:
        state.answer = {"type": "saved", "booking": result["data"]["booking"]}
    else:
        state.answer = {"type": "error", "text": result["error"]}


st.title("Trip Planner Agent")

if "answer" not in state:
    # First screen: the trip request.
    trip = st.text_input("Where do you want to go? (city, dates, budget, likes)")
    if st.button("Plan my trip") and trip:
        ask_agent(trip)
        st.rerun()

elif state.answer["type"] == "question":
    st.info(state.answer["text"])
    reply = st.text_input("Your answer")
    if st.button("Send") and reply:
        # The agent keeps no history, so we send the old message plus the reply.
        ask_agent(state.message + "\n" + reply)
        st.rerun()

elif state.answer["type"] == "plan":
    # The approval screen.
    plan = state.answer["plan"]
    st.warning("Draft plan, not saved yet")
    st.markdown(format_plan(plan))
    if st.button("Yes, save it"):
        approve(plan)
        st.rerun()
    if st.button("No"):
        state.answer = {"type": "cancelled"}
        st.rerun()
    changes = st.text_input("Or write what to change")
    if st.button("Ask for changes") and changes:
        ask_agent(state.message + "\nChanges: " + changes, previous_plan=plan)
        st.rerun()

elif state.answer["type"] == "saved":
    st.success("Plan saved. The agent books nothing. To book, follow these steps:")
    st.markdown(format_booking(state.answer["booking"]))

elif state.answer["type"] == "cancelled":
    st.info("OK, nothing was saved.")

else:  # "error"
    st.error(state.answer["text"])

if "answer" in state and st.button("Start over"):
    state.clear()
    st.rerun()
