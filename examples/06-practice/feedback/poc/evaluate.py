"""Hand-checkable arithmetic for the invented week and an independent cash illustration."""
import argparse
import csv
import json
import math
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parent
ROLES = ["desk", "product", "engineering", "delivery", "platform"]


def rows(name):
    with (ROOT / name).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def ratio(x, n):
    return {"numerator": x, "denominator": n, "value": round(x / n, 4) if n else None}


def assess(batch, additional_cost):
    """Fixed columns and one dispensation window per synthetic item. No model calls."""
    if {r["id"] for r in batch} != {f"S0{i}" for i in range(1, 7)} or len(batch) != 6:
        raise ValueError("Every group must answer the same six distinct questions")
    for r in batch:
        if (r["source"] != "synthetic" or r["eligible"] not in ("0", "1")
                or r["repeat"] not in ("", "0", "1") or r["to_rd"] not in ("0", "1")
                or r["action"] not in ("new", "link", "check", "wait", "config", "miss", "duplicate")
                or r["route"] not in ("missed", "wrong", "correct")
                or r["first_draft"] not in ("missing", "refused", "held", "supported", "unsupported")
                or int(r["returns"]) < 0 or (int(r["returns"]) and not int(r["to_rd"]))
                or min(int(r[col]) for col in ROLES + ["active", "elapsed"]) < 0
                or sum(int(r[col]) for col in ROLES) > int(r["active"])):
            raise ValueError(r)
    completed = [r for r in batch if r["eligible"] == "1"]
    times = sorted(int(r["active"]) for r in completed)
    days = sorted(int(r["elapsed"]) for r in completed)
    review = {col: sum(int(r[col]) for r in batch) for col in ROLES}
    review_minutes = sum(review.values())
    count = lambda key, *values: sum(r[key] in values for r in batch)
    total = sum(int(r["active"]) for r in batch)
    # One week's classroom budget in yuan, hourly rate 120. Review is already included.
    cost = additional_cost + total * 120 / 60
    p90 = math.ceil(.90 * len(times)) - 1
    return {
        "complete": ratio(len(times), len(batch)),
        "open": [r["id"] for r in batch if r["eligible"] == "0"],
        "over_30_or_unfinished_at_30": [r["id"] for r in batch if int(r["elapsed"]) > 30 or
                                       (r["eligible"] == "0" and int(r["elapsed"]) >= 30)],
        "active": ratio(sum(times), len(times)), "active_all": total,
        "median": median(times) if times else None, "p90": times[p90] if times else None,
        "elapsed": ratio(sum(days), len(days)), "elapsed_p90": days[p90] if days else None,
        "elapsed_median": median(days) if days else None,
        "duplicate": ratio(count("action", "duplicate"), count("action", "duplicate", "new")),
        "missed_new": sum(r["action"] != "new" and r["id"] in ("S02", "S06") for r in batch),
        "missed_link": sum(r["action"] not in ("link", "duplicate") and r["id"] == "S01" for r in batch),
        "incomplete_lookup": [r["id"] for r in batch if r["id"] == "S03" or r["id"] == "S06"
                              and r["action"] == "miss"],
        "misrouted": ratio(count("route", "wrong"), count("route", "correct", "wrong")),
        "not_routed": count("route", "missed"),
        "returned": ratio(sum(int(r["returns"]) > 0 for r in batch), count("to_rd", "1")),
        "returns": sum(int(r["returns"]) for r in batch),
        "repeat": ratio(count("repeat", "1"), count("repeat", "1", "0")),
        "follow_incomplete": count("repeat", ""),
        "review_minutes": review, "review_hours": round(review_minutes / 60, 4),
        "review_hours_per_100": round(review_minutes / 60 * 100 / len(batch), 4),
        "unsupported": ratio(count("first_draft", "unsupported"), len(batch) - count("first_draft", "missing")),
        "correct_hold": count("first_draft", "held"), "unjustified_hold": count("first_draft", "refused"),
        "freeze": [r["id"] for r in batch if r["first_draft"] == "unsupported"],
        "sent_error_rate": None, "cost": cost, "cost_per_completion": ratio(cost, len(times))}


def week():
    data, costs = rows("week.csv"), rows("costs.csv")
    if (len(data) != 30 or len(costs) != 5 or
            {r["group"] for r in costs} != set("ABCDE")):
        raise ValueError("Missing or repeated group")
    summary = {}
    for invoice in costs:
        name = invoice["group"]
        charges = sum(int(v) for k, v in invoice.items() if k != "group")
        batch = [r for r in data if r["group"] == name]
        summary[name] = assess(batch, charges)
    paired = {}
    for reference, proposal in (("A", "B"), ("A", "C"), ("A", "E"), ("B", "E"), ("D", "E")):
        def done(g):
            return {r["id"]: int(r["active"]) for r in data if r["group"] == g and r["eligible"] == "1"}
        left, right = done(reference), done(proposal)
        diff = {n: left[n] - right[n] for n in sorted(left.keys() & right.keys())}
        paired[proposal + "_vs_" + reference] = {
            "saved_minutes": diff, "avg": ratio(sum(diff.values()), len(diff)),
            "share": ratio(sum(diff.values()), sum(left[n] for n in diff)),
            "cost_increment": summary[proposal]["cost"] - summary[reference]["cost"]}
    return {"groups": summary, "paired": paired}

def cash(h, share, *, delta=0, overrides=None):
    """Independent illustration. Static payback assumes constant full monthly usage."""
    if not h["illustration"] or h["field_evidence"] is not None:
        raise ValueError("Use only the separate classroom inputs")
    once, monthly = sum(h["initial"].values()), sum(h["ongoing"].values()) + delta
    adoption = h["adoption"]
    choices = [adoption] * 12 if overrides is None else list(overrides)
    if (len(choices) != 12 or any(not 0 <= x <= 1 for x in [share, adoption, *choices])
            or min(h["cases"], h["rate"], once, monthly, h["review"]) < 0
            or h["before_review"] < h["review"]):
        raise ValueError("Check period, units and any new workload separately")
    minutes = h["cases"] * (h["before_review"] - h["review"])
    value = minutes * h["rate"] / 60
    annual_cost = once + 12 * monthly
    balance = -once
    month_end = []
    benefit = 0
    for portion in choices:
        amount = value * portion * share
        benefit += amount
        balance += amount - monthly
        month_end.append(round(balance, 2))
    net = value * adoption * share - monthly
    same = all(k == adoption for k in choices)
    return {"share": share, "annual_hours": round(minutes * sum(choices) / 60, 2),
            "annual_max": value * sum(choices), "annual_cash": benefit,
            "annual_cost": annual_cost, "net": round(benefit - annual_cost, 2),
            "roi_pct": round(100 * (benefit - annual_cost) / annual_cost, 2) if annual_cost else None,
            "break_even_pct": round(100 * annual_cost / (value * sum(choices)), 2)
            if value * sum(choices) else None, "balances": month_end,
            "first_month": next((i for i, v in enumerate(month_end, 1) if v >= 0), None) if once else None,
            "static_months": round(once / net, 2) if net > 0 and same and once else None}


def month():
    h = json.loads((ROOT / "month.json").read_text(encoding="utf-8"))
    return {"steady": [cash(h, p) for p in h["realization"]],
            "ramp": cash(h, 1, overrides=[0, .5] + [1] * 10),
            "at_full_realization": {key: cash(dict(h, **{key: v}), 1,
                                               delta=v if key == "maintenance_delta" else 0)["net"]
                                    for key, v in h["sensitivity"].items()}}


def verify(results):
    groups = results["week"]["groups"]
    brief = [[g["active"]["value"], g["complete"]["numerator"], g["cost"],
              g["review_minutes"], g["freeze"]] for g in groups.values()]
    if ([i[:3] for i in brief] != [[10, 6, 136], [6, 6, 114], [4, 4, 131],
                                   [7, 6, 190], [5, 6, 189]]
            or brief[2][4] != ["S04"] or groups["A"]["returns"] != 3
            or groups["A"]["returned"] != ratio(2, 4) or groups["C"]["unsupported"] != ratio(1, 5)
            or groups["C"]["duplicate"] != ratio(1, 2)):
        raise ValueError(brief)
    demo = results["month"]
    if ([[r[k] for k in ("annual_cost", "net", "roi_pct", "static_months", "first_month",
                         "break_even_pct")] for r in demo["steady"]] !=
            [[66000, 30000, 45.45, 5.33, 6, 68.75], [66000, -18000, -27.27, 48, None, 68.75],
             [66000, -66000, -100, None, None, 68.75]]):
        raise ValueError(demo)
    if demo["ramp"]["first_month"] != 8 or list(demo["at_full_realization"].values()) != [
            1200, 6000, -18000, -8400, -6000]:
        raise ValueError(demo["at_full_realization"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    result = {"scope": "illustration_only", "field_measurements": None, "week": week(), "month": month()}
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if args.check:
        verify(result)
