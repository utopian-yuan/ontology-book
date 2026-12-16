"""第五章的五项纸笔试算。省略项目名会逐项计算，--check 再对照独立答案。"""
import argparse
import json
from copy import deepcopy
from datetime import date
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent


def read(filename):
    return json.loads((HERE / filename).read_text(encoding="utf-8"))


def run(tasks):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task", nargs="?", default="all", choices=["all", *tasks])
    parser.add_argument("--check", action="store_true", help="核对所选项目的全部结果")
    args = parser.parse_args()
    chosen = tasks if args.task == "all" else [args.task]
    results = {name: tasks[name]() for name in chosen}
    print(json.dumps(results, ensure_ascii=False, indent=2))
    if args.check:
        expected = read("expected.json")
        for name, answer in results.items():
            if answer != expected[name]:
                raise SystemExit(f"{name} 与 expected.json 中的预期不同，请逐项比对。")


def lots(book):
    """本例只查周一已签收的四批。检查台账已查全，签署登记的覆盖范围另给。"""
    receipts = book["周一到货签收"]
    needed = set(book["必检项"])
    completed, rows = [], {}
    for batch, receiver in receipts.items():
        checked = {item for key, item, result in book["检查记录"]
                   if key == batch and result in {"合格", "不合格"}}
        done = needed.issubset(checked)
        signer, conclusion = book["签单"].get(batch, (None, None))
        if not done:
            verdict = "暂不计入"
        elif signer in book["验收授权"] and conclusion in {"合格", "不合格"}:
            verdict = "计入" if conclusion == "合格" else "不计入"
        elif batch in book["签署登记已查全"]:
            verdict = "不计入"
        else:
            verdict = "待核"
        if done:
            completed.append(batch)
        rows[batch] = {"甲仓": "计入" if receiver else "不计入", "乙仓": verdict}
    return {
        "截至": book["截至"], "表 5-2": rows,
        "已签收": [b for b in rows if rows[b]["甲仓"] == "计入"],
        "检查完成": completed,
        "确认合格": [b for b in rows if rows[b]["乙仓"] == "计入"],
        "合格与否待核": [b for b in rows if rows[b]["乙仓"] == "待核"],
        "还没查完": [b for b in rows if b not in completed],
    }


def review(book):
    trials = {}
    for change in ("原表", "补回 B04 的授权合格单", "查全 B04 登记，确认未签", "B02 的签署人改为周工"):
        copy = deepcopy(book)
        if change == "补回 B04 的授权合格单":
            copy["签单"]["B04"] = ["林工", "合格"]
            copy["签署登记已查全"].append("B04")
        elif change == "查全 B04 登记，确认未签":
            copy["签署登记已查全"].append("B04")
        elif change == "B02 的签署人改为周工":
            copy["签单"]["B02"][0] = "周工"
        result = lots(copy)
        trials[change] = {key: result[key] for key in ("确认合格", "合格与否待核", "还没查完")}
        trials[change]["B02 签单"] = copy["签单"]["B02"]
    return trials


def history(old):
    """枚举哪些批次合格，不枚举它们的来源。签收单不约束合格与否。"""
    batches = old["各行都写已收货"]
    options = [list(group) for n in range(len(batches) + 1) for group in combinations(batches, n)]
    steps = {}

    def record(name):
        sizes = [len(group) for group in options]
        steps[name] = {"合格批数范围": [min(sizes), max(sizes)], "可能的合格名单": options}

    record("原表")
    for batch, fact in old["依次补回"]:
        if fact in {"验收合格", "验收不合格"}:
            options = [group for group in options if (batch in group) == (fact == "验收合格")]
        elif fact != "签收":
            raise ValueError(fact)
        record(f"再确认 {batch} {fact}")
    return steps


def temperature(data):
    def select(sources):
        cells = []
        for source, field in sources.items():
            for i, value in enumerate(field["数值"], 1):
                if value == field.get("填充值"):
                    reason = "填充值"
                elif any(k in field and field[k] != v for k, v in data["目标"].items()):
                    reason = "字段不符"
                elif missing := [k for k in data["目标"] if k not in field]:
                    reason = "待核" + "、".join(missing)
                else:
                    reason = "原始候选值"
                cells.append([source, field["字段"], i, value, reason])
        return cells

    hidden = deepcopy(data["来源"])
    del hidden["甲表"]["温标"]
    return {"原表": select(data["来源"]), "隐去甲表温标": select(hidden)}


def dates(log):
    properties = {"提交": "dateSubmitted", "接受": "dateAccepted", "正式发布": "issued"}
    cutoff = date.fromisoformat(log["截止日"])
    rows = [[name, day, action, properties[action]] for name, day, action in log["同一版本"]]
    by_name, = (r for r in rows if r[0] == "published")
    issued, = (r for r in rows if r[-1] == "issued")
    event = log["另一系统的写入动作"]
    return {
        "原日志与属性": rows,
        "截至": log["截止日"],
        "误取 published 会列入": date.fromisoformat(by_name[1]) <= cutoff,
        "按正式发布日期列入": date.fromisoformat(issued[1]) <= cutoff,
        "另一系统单独一行": [*by_name[:2], event, properties[event]],
    }


if __name__ == "__main__":
    data = read("data.json")
    run({"lots": lambda: lots(data["台账"]), "history": lambda: history(data["旧表"]),
         "temperature": lambda: temperature(data["温度"]), "review": lambda: review(data["台账"]),
         "dates": lambda: dates(data["编辑日志"])})
