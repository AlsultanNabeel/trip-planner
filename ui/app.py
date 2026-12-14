"""User interface. Owner: Linda. STUB: a tiny command-line loop to try the flow."""
from agent import approve_plan, run_agent


def main() -> None:
    user_id = "demo"
    message = input("Where do you want to go? ")
    result = run_agent(user_id, message)
    print(result)
    data = result.get("data", {})
    if result["ok"] and data.get("type") == "plan" and input("Approve? (y/n) ").lower() == "y":
        print(approve_plan(user_id, data["plan"]))


if __name__ == "__main__":
    main()
