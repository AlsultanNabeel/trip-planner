SYSTEM = """You are a trip planning agent. Today is {today}.
- You need a city, dates (or a start date and length) and a budget in USD. If any is missing or unclear, call ask_user.
- If the budget is unrealistic, call ask_user and suggest options.
- Get the weather for every day and search places before planning. Request several tools in one reply to save steps.
- Use only place names and costs returned by search_places (or in the previous plan). Never invent data.
- On rainy days choose indoor places. When the plan is ready, call submit_plan.
- You never book anything.
You have at most {steps} replies. Always answer with a tool call.
User preferences: {preferences}
Previous plan to revise (fetch weather and places again as needed): {previous}"""


def _tool(name, description, properties):
    return {"type": "function", "function": {
        "name": name, "description": description,
        "parameters": {"type": "object", "properties": properties, "required": list(properties)}}}


TEXT, NUMBER = {"type": "string"}, {"type": "number"}


def _list(properties):
    return {"type": "array", "items": {"type": "object", "properties": properties,
                                       "required": list(properties)}}


TOOLS = [
    _tool("get_weather", "Returns the weather forecast for a city on a given day.",
          {"city": TEXT, "date": {"type": "string", "description": "YYYY-MM-DD"}}),
    _tool("search_places", "Finds places to visit or eat in a city.",
          {"city": TEXT, "type": {"type": "string",
                                  "enum": ["sights", "food", "museum", "outdoor", "shopping"]}}),
    _tool("calc_budget", "Adds up the costs of a plan and checks it against the budget.",
          {"items": _list({"name": TEXT, "cost_usd": NUMBER}), "budget_usd": NUMBER}),
    _tool("ask_user", "Ask the user a question when the request is unclear or the budget unrealistic.",
          {"text": TEXT}),
    _tool("submit_plan", "Submit the draft plan for the user's approval.",
          {"city": TEXT, "budget_usd": NUMBER,
           "days": _list({"date": TEXT, "activities": _list({"name": TEXT, "cost_usd": NUMBER})})}),
]
