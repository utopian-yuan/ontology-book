"""第 8 章 · 两种时刻与更正记录。教学数据只在内存中变更。"""

import argparse
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def read(name):
    return json.loads((HERE / name).read_text(encoding="utf-8"))


def deliveries(data):
    # 本例时间均在同一天，按 HH:MM 排序。只对完整且次序明确的手续回放。
    def facts(cutoff=None):
        events = {}
        for _, event, occurred, received, action, ticket in data["messages"]:
            if cutoff and received > cutoff:
                continue
            fact = (occurred, action, ticket)
            if events.setdefault(event, fact) != fact:
                raise ValueError(f"{event} 的重发与原事件冲突")
        return events

    def state(at, events):
        loan = None
        for when, action, ticket in sorted(events.values()):
            if when > at:
                break
            if action == "借出" and loan is None:
                loan = ticket
            elif action == "归还" and ticket == loan:
                loan = None
            else:
                raise ValueError(f"{ticket} 手续断开，请核查")
        return "在库" if loan is None else f"外借 {loan}"

    all_events = facts()
    return {"投递": len(data["messages"]), "事件": len(all_events),
            "借出": sum(v[1] == "借出" for v in all_events.values()),
            "实际与查询台": {at: [state(at, all_events), state(at, facts(at))]
                          for at in data["at"]}}


def history(data):
    # 均为三月日号。每行依次为记录起止、业务起止，止日不计。
    def contains(day, start, stop):
        return start <= day and (stop is None or day < stop)

    output = {}
    for case, end in {"原表": data["rows"]["H1"][1], **data["changes"]}.items():
        rows = {key: row[:] for key, row in data["rows"].items()}
        rows["H1"][1] = end
        output[case] = {}
        for known in data["recorded"]:
            keys = [k for k, row in rows.items() if contains(known, *row[:2])]
            answers = "暂停判断"
            if len(keys) == 1:
                interval = rows[keys[0]][2:]
                answers = ["r2" if contains(d, *interval) else None for d in data["business"]]
            output[case][str(known)] = [keys, answers]
    return output


EXERCISES = {
    "deliveries": deliveries,
    "history": history,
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
