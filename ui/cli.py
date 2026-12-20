"""Command-line interface for the Trip Planner Agent (ui/, owner: Nabeel).

Run from the repo root:  python -m ui.cli

Flow:
1. The user writes a trip request (city, dates, budget, likes).
2. The agent answers with a question, a draft plan, or an error.
3. A draft plan is shown on the approval screen. Nothing is saved or
   booked until the user types "yes" (human in the loop).
"""
from dotenv import load_dotenv

load_dotenv()  # the agent reads LLM_API_KEY from the environment

import agent  # noqa: E402  (must come after load_dotenv)

USER_ID = "demo-user"


def format_plan(plan):
    """Turns a plan (see CONTRACT.md) into readable text."""
    lines = [f"Trip to {plan['city']}"]
    for day in plan["days"]:
        lines.append(f"\n{day['date']}  ({day['weather']})")
        for activity in day["activities"]:
            lines.append(f"  - {activity['name']}: ${activity['cost_usd']}")
    lines.append(f"\nTotal: ${plan['total_usd']}  (budget: ${plan['budget_usd']})")
    return "\n".join(lines)


def format_booking(booking):
    """Turns the booking list from approve_plan into readable text."""
    lines = []
    for item in booking:
        lines.append(f"\n{item['item']}\n  Link: {item['link']}")
        for number, step in enumerate(item["steps"], start=1):
            lines.append(f"  {number}. {step}")
    return "\n".join(lines)


def approval_screen(plan):
    """Shows the draft plan and returns the user's answer: yes, no, or changes."""
    print("\n===== Draft plan (not saved yet) =====")
    print(format_plan(plan))
    print("======================================")
    return input("Approve? Type yes, no, or what you want to change: ").strip()


def main():
    print("Trip Planner Agent")
    message = input("Where do you want to go? (city, dates, budget, likes): ").strip()
    previous_plan = None

    while True:
        result = agent.run_agent(USER_ID, message, previous_plan)
        if not result["ok"]:
            print("Error:", result["error"])
            return
        answer = result["data"]

        if answer["type"] == "error":
            print("Error:", answer["text"])
            return

        if answer["type"] == "question":
            # The agent keeps no history, so we send the old message plus the reply.
            reply = input(answer["text"] + " ").strip()
            message += "\n" + reply
            continue

        # answer["type"] == "plan": the approval screen
        plan = answer["plan"]
        choice = approval_screen(plan)

        if choice.lower() == "yes":
            approved = agent.approve_plan(USER_ID, plan)
            if not approved["ok"]:
                print("Error:", approved["error"])
                return
            print("\nPlan saved. The agent books nothing. To book, follow these steps:")
            print(format_booking(approved["data"]["booking"]))
            return

        if choice.lower() == "no":
            print("OK, nothing was saved.")
            return

        # Anything else is a change request: ask the agent for a new plan.
        message += "\nChanges: " + choice
        previous_plan = plan


if __name__ == "__main__":
    main()
