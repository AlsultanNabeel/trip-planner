"""Offline tests with a scripted model and fake tools: python -m unittest agent.test_agent"""
import json, unittest
from agent import run_agent, approve_plan

ok = lambda data: {"ok": True, "data": data}
MEMORY = {"load_preferences": lambda u: ok({"likes": [], "dislikes": [], "past_plans": []}),
          "save_plan": lambda u, p: ok({"saved": True})}
TOOLS = {
    "get_weather": lambda city, date: ok({"temp_c": 20, "condition": "rainy", "rain_chance": 90}),
    "search_places": lambda city, type: ok([
        {"name": "Park", "indoor": False, "est_cost_usd": 0},
        {"name": "Museum", "indoor": True, "est_cost_usd": 10}]),
    "calc_budget": lambda items, budget_usd: ok({
        "total_usd": sum(i["cost_usd"] for i in items),
        "within_budget": sum(i["cost_usd"] for i in items) <= budget_usd}),
    "make_booking_info": lambda item, city: ok({"link": "https://example.com", "steps": ["Open"]}),
}


def call(name, **args):
    return {"id": name, "function": {"name": name, "arguments": json.dumps(args)}}


def script(*replies):
    queue = list(replies)
    return lambda messages, tools: {"role": "assistant", "tool_calls": queue.pop(0)}


def plan(place):
    return call("submit_plan", city="Rome", budget_usd=50,
                days=[{"date": "2027-01-05", "activities": [{"name": place, "cost_usd": 1}]}])


FETCH = [call("get_weather", city="Rome", date="2027-01-05"),
         call("search_places", city="Rome", type="sights")]


def run(llm, tools=TOOLS):
    return run_agent("u1", "Rome, 5 Jan 2027, $50", llm=llm, tools=tools, memory=MEMORY)["data"]


class AgentTests(unittest.TestCase):
    def test_rain_forces_indoor_and_real_cost(self):
        result = run(script(FETCH, [plan("Park")], [plan("Museum")]))
        self.assertEqual(result["plan"]["total_usd"], 10)

    def test_invented_place_is_rejected(self):
        result = run(script(FETCH, [plan("Fake")], [plan("Museum")]))
        self.assertEqual(result["plan"]["days"][0]["activities"][0]["name"], "Museum")

    def test_unclear_request(self):
        self.assertEqual(run(script([call("ask_user", text="Which city?")]))["type"], "question")

    def test_no_results(self):
        tools = {**TOOLS, "search_places": lambda city, type: {"ok": False, "error": "no places found"}}
        self.assertIn("no places found", run(script(FETCH), tools)["text"])

    def test_api_crash(self):
        tools = {**TOOLS, "get_weather": lambda city, date: 1 / 0}
        self.assertEqual(run(script(FETCH), tools)["type"], "error")

    def test_wrong_tool_name_twice(self):
        self.assertEqual(run(script([call("fly")], [call("fly")]))["type"], "error")

    def test_step_limit(self):
        self.assertIn("in time", run(script(*[FETCH] * 8))["text"])

    def test_approve(self):
        draft = run(script(FETCH, [plan("Museum")]))["plan"]
        self.assertTrue(approve_plan("u1", draft, tools=TOOLS, memory=MEMORY)["data"]["saved"])


if __name__ == "__main__":
    unittest.main()
