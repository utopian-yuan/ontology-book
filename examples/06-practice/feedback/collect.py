"""Run and compare the printed exercises without using saved observations as answers."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "results"
RUNS = {
    "all": ["practice.py", "all"],
    **{mode: ["practice.py", mode] for mode in (
        "materials", "model", "app", "paths", "answers", "trace", "compare", "holdout", "release")},
    "poc": ["poc/evaluate.py"], "issue": ["issue.py"], "handoff": ["handoff.py"],
    "scope": ["../../04-applications/ch20-runtime/check_scope.py"]
}


def execute():
    results = {}
    for label, command in RUNS.items():
        run = subprocess.run([sys.executable, "-B", *command, "--check"], cwd=ROOT,
                             check=True, text=True, stdout=subprocess.PIPE, encoding="utf-8")
        results[label] = json.loads(run.stdout)
    return results


def table(report):
    groups = report["week"]["groups"]
    order = list("ABCDE")
    items = [("完成／受理", "complete"), ("完成项平均操作分钟", "active"),
             ("中位操作分钟", "median"), ("第九十百分位操作分钟", "p90"),
             ("完成项平均历时分钟", "elapsed"), ("中位历时分钟", "elapsed_median"),
             ("第九十百分位历时分钟", "elapsed_p90"), ("超过三十分钟或到时未完", "over_30_or_unfinished_at_30"),
             ("全体占用分钟，含未完成", "active_all"), ("重复／实际新建", "duplicate"),
             ("应建未建", "missed_new"), ("应关联未关联", "missed_link"),
             ("范围不足或查单超时", "incomplete_lookup"), ("首派错误／首派", "misrouted"),
             ("漏派", "not_routed"), ("退回过／已交研发", "returned"), ("共退回几次", "returns"),
             ("再问／满七天", "repeat"), ("不足七天", "follow_incomplete"),
             ("复核分钟，依次为客服、产品、研发、交付、平台", "review_minutes"),
             ("复核人时／百份受理", "review_hours_per_100"), ("无据承诺／受评首稿", "unsupported"),
             ("正确暂缓", "correct_hold"), ("无故拒答", "unjustified_hold"), ("实发错误率", "sent_error_rate"),
             ("须先停查的题号", "freeze"), ("教学周总成本（元）", "cost"),
             ("每项合格成本（元）", "cost_per_completion")]

    def display(group, key):
        entry = groups[group][key]
        if entry is None:
            return "不适用"
        if isinstance(entry, list):
            return "、".join(entry) or "无"
        if key == "review_minutes":
            return "／".join(str(entry[k]) for k in ("desk", "product", "engineering", "delivery", "platform"))
        if isinstance(entry, dict):
            if key in ("active", "elapsed", "cost_per_completion"):
                return str(entry["value"]) if entry["denominator"] else "不适用"
            return f"{entry['numerator']}/{entry['denominator']}" if entry["denominator"] else "不适用"
        return str(entry)

    text = ["# 一周怎样计分", "", "FD-01 · POC-1。仅为合成教学数据。S01 至 S06 各组各做一遍。"
            "先查未完成、错误与分母，再看配对的操作时间。", "",
            "| 第 30 章用到的数 | A | B | C | D | E |", "| --- | --- | --- | --- | --- | --- |"]
    for label, key in items:
        text.append("| " + label + " | " + " | ".join(display(k, key) for k in order) + " |")
    text.extend(["", "## 只在两边都完成的题上相减", "",
                 "用前者的用时减后者。正数为节时，负数为更慢，空缺表示不能配对。费用差另按全周后者减前者。"
                 "只看能配对的题可能漏掉最难的任务，应同时核对上表第一行。", "",
                 "| 从哪一组换到哪一组 | S01 | S02 | S03 | S04 | S05 | S06 | 全周增加费用（元） |",
                 "| --- | --- | --- | --- | --- | --- | --- | --- |"])
    for key, row in report["week"]["paired"].items():
        after, before = key.split("_vs_")
        cells = [str(row["saved_minutes"].get("S0" + str(i), "缺")) for i in range(1, 7)]
        text.append(f"| {before} → {after} | " + " | ".join(cells) + f" | {row['cost_increment']} |")
    return "\n".join([*text, "", "回到[逐题资料](../poc/week.csv)、[费用分项](../poc/costs.csv)和"
                      "[事先约定](../poc/plan.md)。[完整记录](poc.json)的 month 另用独立假设。", ""])


def verify_results(write=False):
    results = execute()
    if write:
        OUT.mkdir(exist_ok=True)
    for key, value in results.items():
        path = OUT / (key + ".json")
        if write:
            path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        elif value != json.loads(path.read_text(encoding="utf-8")):
            raise ValueError(f"{path.name} differs. Inspect new observations before updating.")
    path = OUT / "计分表.md"
    summary = table(results["poc"])
    if write:
        path.write_text(summary, encoding="utf-8")
    elif path.read_text(encoding="utf-8") != summary:
        raise ValueError("Review the displayed table.")
    return {"comparisons": list(results), "U": len(results["all"]) - 1,
            "holdout": results["holdout"]["holdout"], "applications_sent": results["answers"]["sent"],
            "checks": len(results["compare"]) - 1, "group_costs": {
                code: item["cost"] for code, item in results["poc"]["week"]["groups"].items()},
            "field_measurements": results["poc"]["field_measurements"]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--write", action="store_true", help="replace the reference observations")
    action.add_argument("--check", action="store_true", help="compare with saved observations (default)")
    args = parser.parse_args()
    print(json.dumps(verify_results(args.write), ensure_ascii=False, indent=2))
