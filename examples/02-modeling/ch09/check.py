"""第 9 章 · 把建议、审批和动作分开。教学数据只在内存中变更。"""

import argparse
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def read(name):
    return json.loads((HERE / name).read_text(encoding="utf-8"))


def decisions(data):
    def draft(days, pending):
        hits = []
        if days >= 7:
            hits.append("甲")
        if days >= 14 and pending:
            hits.append("乙")
        return hits

    def decide(days, pending, threshold=7):
        if days < 0 or type(pending) is not bool:
            raise ValueError("超出表 9-6 的输入范围")
        if days >= 14 and pending:
            return "人工复核"
        return "提醒" if days >= threshold else "无需提醒"

    def replay(threshold):
        return {k: decide(*v, threshold) for k, v in data["tickets"].items()}

    before, after = replay(7), replay(10)
    old = {k for k, v in before.items() if v == "提醒"}
    new = {k for k, v in after.items() if v == "提醒"}
    return {"原条款": [draft(*row) for row in data["raw"]],
            "假定有和无": [[decide(d, True), decide(d, False)] for d in data["unknown"]],
            "七天": before, "十天": after, "移出提醒": sorted(old - new),
            "新增提醒": sorted(new - old)}


def handoff(data):
    project = data["project"]
    counts = []
    for route in data["routes"]:
        feedback, decisions_made, confirmed = set(), [], set()
        for version in route:
            feedback.add(data["feedback"])
            decisions_made.append(version)
            if version == "E2":
                confirmed.add(data["defect"])
                break
        counts.append([len(feedback), len(decisions_made), len(confirmed)])

    def action(reply, right, approval_project):
        # 本题除项目外，审批范围、证据、用途和期限都已核准。
        if reply == "未知":
            return "待查"
        if reply != "查全无单":
            return "关联 " + reply if right == "关联" else "缺关联权"
        if right != "建单":
            return "缺建单权"
        return "提交创建" if approval_project == project else "待审批"

    # 从空簿另起一次试验，两个不同的获准请求指向同一个项目和缺陷。
    tickets, receipts, trace = {}, {}, []
    key = (project, data["defect"])
    for request in data["requests"]:
        if request in receipts:
            trace.append([request, "重放", receipts[request]])
            continue
        reason = "已有"
        if key not in tickets:
            tickets[key] = f"T{data['nextTicket'] + len(tickets)}"
            reason = "新建"
        receipts[request] = tickets[key]
        trace.append([request, reason, tickets[key]])
    return {"反馈分诊缺陷": counts,
            "办理": [action(*row) for row in data["lookup"]],
            "按顺序处理": trace, "新增": len(tickets)}


EXERCISES = {
    "decisions": decisions,
    "handoff": handoff,
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("exercise", nargs="?", choices=EXERCISES, help="默认运行本章所有小实验")
    parser.add_argument("--check", action="store_true", help="与独立保存的预期结果逐项比较")
    args = parser.parse_args()
    data = read("data.json")
    selected = [args.exercise] if args.exercise else EXERCISES
    results = {key: EXERCISES[key](data[key]) for key in selected}
    print(json.dumps(results, ensure_ascii=False, indent=2))
    if args.check:
        expected = read("expected.json")
        if not args.exercise and set(expected) != set(EXERCISES):
            raise SystemExit("实验名称与预期结果不一致")
        for key, computed in results.items():
            if computed != expected[key]:
                raise SystemExit(f"{key} 的结果和 expected.json 不一致，请核对输入和推导")


if __name__ == "__main__":
    main()
