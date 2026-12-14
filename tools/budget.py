"""Budget tool. Owner: Nabeel. This one needs no API, so it is already real."""


def calc_budget(items: list, budget_usd: float) -> dict:
    """Adds up the costs of a plan and checks it against the budget.

    Input: items (list of {"name": text, "cost_usd": number}), budget_usd (number).
    Output data: {"total_usd": number, "within_budget": bool, "difference_usd": number}
    """
    try:
        total = round(sum(float(item["cost_usd"]) for item in items), 2)
        budget = float(budget_usd)
    except (TypeError, KeyError, ValueError):
        return {"ok": False, "error": "items need a numeric cost_usd and budget must be a number"}
    return {
        "ok": True,
        "data": {
            "total_usd": total,
            "within_budget": total <= budget,
            "difference_usd": round(budget - total, 2),
        },
    }
