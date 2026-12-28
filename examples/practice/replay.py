"""六组独立教学数据。只在内存中计算，不调用业务系统。"""
import json
from fractions import Fraction


def overdue(items):
    # 同一行同时满足，空白留作待查。
    return [key for key, due, accepted, exempt in items
            if due < 0 and accepted is False and exempt is False]


def recover(key, customer, event, rows, can_read=True):
    if not can_read:
        return "无权查证"
    matches = [r for r in rows if r[:3] == (key, customer, event)]
    if len(matches) != 1:
        return "待对账"
    return "已分派" if matches[0][3] else "已创建，未分派"


def submit(lines, divisible):
    # 仅用于本题。无抵扣、已付或留款，其他送审条件已经满足。
    if not divisible and not all(ok for _, ok in lines):
        return "待复核"
    return sum(amount for amount, ok in lines if ok)


def tool_at(installs, at):
    # 假设只查 MC-07 的同一个刀位。交接时刻归入新记录。
    matches = [tool for start, end, tool in installs if start <= at < end]
    return matches[0] if len(matches) == 1 else "待复核"


def replay():
    first = ("甲", -1, True, False)
    delays = [overdue([first, ("乙", day, accepted, False)])
              for day, accepted in [(1, False), (-1, False), (-1, None)]]
    ledger = [("K1", "C1", "E1", None), ("K2", "C1", "E2", "负责人")]
    checks = [recover("K1", "C1", "E1", ledger),
              recover("K1", "C1", "E2", ledger),
              recover("K1", "C1", "E1", ledger, False)]

    relevant = {"A", "B", "C", "D"}
    returned = set(["A", "A", "B", "C", "E", "F"])
    hits = len(returned & relevant)
    metrics = [str(Fraction(hits, len(group))) for group in (relevant, returned)]

    invoice = [(60000, True), (40000, False)]
    amounts = [sum(value for value, _ in invoice), submit(invoice, True), submit(invoice, False)]
    installs = [(8, 11, "T-118"), (11, 16, "T-119")]
    tools = [tool_at(installs, t) for t in [10, 11, 16]]

    weights = [25, 20, 15, 15, 10, 10, 5]
    marks = [5, 4, 3, 4, 3, 4, 2]
    total = sum(w * v for w, v in zip(weights, marks, strict=True))
    score = [sum(weights), f"{total / 100:.2f}"]
    return {"交付": delays, "查证": checks, "召回率与查准率": metrics,
            "发票": amounts, "刀具": tools, "权重与得分": score}


if __name__ == "__main__":
    print(json.dumps(replay(), ensure_ascii=False, indent=2))
