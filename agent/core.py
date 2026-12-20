import datetime, importlib, json
from . import config
from .llm import call_llm
from .prompts import SYSTEM, TOOLS

DATA_TOOLS = ("get_weather", "search_places", "calc_budget")


class AgentError(Exception):
    """Carries a short message that is safe to show to the user."""


def _ok(data):
    return {"ok": True, "data": data}


def _function(overrides, package, name):
    if overrides is not None:
        return overrides[name]
    return getattr(importlib.import_module(package), name)


def _safe(overrides, package, name, *args, **kwargs):
    """Call a teammate's function, retrying once. Returns its data."""
    error = "unexpected response"
    for _ in range(2):
        try:
            result = _function(overrides, package, name)(*args, **kwargs)
            if result["ok"]:
                return result["data"]
            error = result["error"]
        except Exception:
            error = "the service is not available"
    raise AgentError(f"{name} failed: {error}")


def _ask_model(llm, messages):
    for _ in range(2):
        try:
            return llm(messages, TOOLS)
        except Exception:
            pass
    raise AgentError("The AI model is not reachable. Please try again.")


def _parse(call):
    """Return (name, args), or raise ValueError for invalid model output."""
    try:
        name = call["function"]["name"]
        args = json.loads(call["function"]["arguments"])
        spec = next(t["function"] for t in TOOLS if t["function"]["name"] == name)
        if not all(key in args for key in spec["parameters"]["required"]):
            raise ValueError("missing arguments")
    except (KeyError, TypeError, StopIteration) as exc:
        raise ValueError("unknown tool or bad arguments") from exc
    return name, args


def _build_plan(args, seen, tools):
    """Check the model's draft against real tool data. ValueError = please revise."""
    try:
        budget = float(args["budget_usd"])
        days, items = [], []
        for day in args["days"]:
            date = datetime.date.fromisoformat(day["date"]).isoformat()
            weather = seen["weather"].get((args["city"].lower(), date))
            if weather is None:
                raise ValueError(f"call get_weather for {args['city']} on {date} first")
            rainy = weather["condition"] == "rainy" or weather["rain_chance"] >= config.RAIN_LIMIT
            activities = []
            for activity in day["activities"]:
                name = activity["name"]
                place = seen["places"].get(name)
                if place is None:
                    old = seen["previous"].get(name)
                    if old is None:
                        raise ValueError(f"'{name}' did not come from search_places")
                    if rainy and old["date"] != date:
                        raise ValueError(f"search again to check '{name}' is indoor")
                    cost = old["cost_usd"]
                else:
                    if rainy and not place["indoor"]:
                        raise ValueError(f"'{name}' is outdoor but {date} is rainy")
                    cost = place["est_cost_usd"]
                activities.append({"name": name, "cost_usd": cost})
            if not activities:
                raise ValueError(f"{date} has no activities")
            items += activities
            days.append({"date": date, "weather": weather["condition"], "activities": activities})
    except (KeyError, TypeError, AttributeError) as exc:
        raise ValueError("the plan has the wrong format") from exc
    if not days:
        raise ValueError("the plan has no days")
    money = _safe(tools, "tools", "calc_budget", items=items, budget_usd=budget)
    if not money["within_budget"]:
        raise ValueError(f"total {money['total_usd']} is over budget {budget}; "
                         "choose cheaper places or call ask_user")
    return {"city": args["city"], "days": days,
            "total_usd": money["total_usd"], "budget_usd": budget}


def _loop(user_id, user_message, previous_plan, llm, tools, memory):
    preferences = _safe(memory, "db", "load_preferences", user_id)
    seen = {"weather": {}, "places": {}, "previous": {}}
    for day in (previous_plan or {}).get("days", []):
        for activity in day["activities"]:
            seen["previous"][activity["name"]] = {**activity, "date": day["date"]}
    messages = [
        {"role": "system", "content": SYSTEM.format(
            today=datetime.date.today().isoformat(), steps=config.MAX_STEPS,
            preferences=json.dumps(preferences), previous=json.dumps(previous_plan))},
        {"role": "user", "content": user_message},
    ]
    bad_outputs = 0

    def invalid():
        nonlocal bad_outputs
        bad_outputs += 1
        if bad_outputs > 1:
            raise AgentError("The AI model gave an invalid answer twice. Please try again.")

    for _ in range(config.MAX_STEPS):
        reply = _ask_model(llm, messages)
        calls = reply.get("tool_calls") or []
        messages.append(reply)
        if not calls:
            invalid()
            messages.append({"role": "user", "content": "Answer with a tool call."})
            continue
        for call in calls:
            try:
                name, args = _parse(call)
            except ValueError as exc:
                invalid()
                output = {"ok": False, "error": str(exc)}
            else:
                if name == "ask_user":
                    return {"type": "question", "text": str(args["text"])}
                if name == "submit_plan":
                    try:
                        return {"type": "plan", "plan": _build_plan(args, seen, tools)}
                    except ValueError as exc:
                        output = {"ok": False, "error": str(exc)}
                else:
                    wanted = next(t["function"]["parameters"]["required"]
                                  for t in TOOLS if t["function"]["name"] == name)
                    args = {key: args[key] for key in wanted}
                    data = _safe(tools, "tools", name, **args)
                    if name == "get_weather":
                        seen["weather"][(str(args["city"]).lower(), args["date"])] = data
                    elif name == "search_places":
                        seen["places"].update({p["name"]: p for p in data})
                    output = _ok(data)
            messages.append({"role": "tool", "tool_call_id": call.get("id", ""),
                             "content": json.dumps(output)})
    raise AgentError("I could not finish a plan in time. Try a shorter or simpler trip.")


def run_agent(user_id, user_message, previous_plan=None, *, llm=None, tools=None, memory=None):
    """llm, tools and memory are only for tests."""
    if not str(user_message or "").strip():
        return _ok({"type": "question",
                    "text": "Where do you want to go, on which dates, and with what budget?"})
    try:
        return _ok(_loop(user_id, user_message, previous_plan, llm or call_llm, tools, memory))
    except AgentError as exc:
        return _ok({"type": "error", "text": str(exc)})
    except Exception:
        return _ok({"type": "error", "text": "Something went wrong. Please try again."})


def approve_plan(user_id, plan, *, tools=None, memory=None):
    """Call only after the user approves."""
    try:
        names = dict.fromkeys(a["name"] for d in plan["days"] for a in d["activities"])
        booking = []
        # Booking info first, so a failure here leaves nothing saved.
        for name in names:
            info = _safe(tools, "tools", "make_booking_info", name, plan["city"])
            booking.append({"item": name, "link": info["link"], "steps": info["steps"]})
        _safe(memory, "db", "save_plan", user_id, plan)
        return _ok({"saved": True, "booking": booking})
    except AgentError as exc:
        return {"ok": False, "error": str(exc)}
    except Exception:
        return {"ok": False, "error": "Could not approve this plan."}
