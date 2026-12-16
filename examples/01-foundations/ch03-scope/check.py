"""Chapter 3. Run the fictional contract checks without a database or network."""

from __future__ import annotations

import argparse
import json
from datetime import date, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent


def classify(row, first, last):
    """A known exclusion is decisive even if another condition is unknown."""
    status = row["status"]
    raw = row["notice_by"]
    deadline = date.fromisoformat(raw) if raw is not None else None
    if status == "已终止":
        return "排除", "已终止"
    if deadline is not None and deadline < first:
        return "排除", "早于起日"
    if deadline is not None and deadline > last:
        return "排除", "晚于末日"
    missing = []
    if status != "履行中":
        missing.append("履行状态")
    if deadline is None:
        missing.append("通知截止日")
    if missing:
        return "待核", "、".join(missing)
    return "候选", raw


def screen(rows, on, rule):
    last = on + timedelta(days={"v1": 7, "v2": 6}[rule])
    result = {"规则": rule, "起日": on.isoformat(), "末日": last.isoformat(),
              "候选": [], "待核": [], "排除": [], "逐行": []}
    seen = set()
    for i, row in enumerate(rows, 1):
        key = row["id"]
        if key in seen:
            raise ValueError(f"请先核对重复的合同标识 {key}")
        seen.add(key)
        group, reason = classify(row, on, last)
        result[group].append(key)
        result["逐行"].append({"行": i, "合同": key, "判断": group, "依据或待补项": reason})
    return result


def lists(data):
    on = date.fromisoformat(data["on"])
    return {data["snapshot"]: screen(data["rows"], on, "v1")}


def coverage(data):
    # The three receipts describe independent hypothetical deliveries.
    on = date.fromisoformat(data["on"])
    pair = [row for row in data["rows"] if row["id"] in ("乙", "丙")]
    receipts = {
        "全量": "本部门这次快照",
        "首批": "本部门已收到的第一批",
        "来源未明": "仅这两行",
    }
    result = {}
    for receipt, scope in receipts.items():
        report = screen(pair, on, "v1")
        result[receipt] = {
            "检查范围": scope,
            "候选数": len(report["候选"]),
            "待核数": len(report["待核"]),
            "已查": [r["合同"] for r in report["逐行"]],
        }
    later = [row for row in data["rows"] if row["id"] == "甲"]
    result["首批再收到甲"] = screen(pair + later, on, "v1")["候选"]
    return result


def changes(data):
    on = date.fromisoformat(data["on"])
    rows = data["rows"]
    copies = (
        ("原样", rows, "v1"),
        ("只补辛", rows + [data["extra"]], "v1"),
        ("只换规则", rows, "v2"),
        ("只漏甲", [r for r in rows if r["id"] != "甲"], "v1"),
    )
    result = {}
    for name, batch, rule in copies:
        report = screen(batch, on, rule)
        trace = {r["合同"]: r for r in report["逐行"]}
        result[name] = {
            "读取行数": len(batch), "规则": rule, "末日": report["末日"],
            "候选": report["候选"], "待核": report["待核"], "排除": report["排除"],
            "甲的去向": trace["甲"]["判断"] if "甲" in trace else "未收到",
        }
    return result


PARTS = {"list": lists, "zero": coverage, "change": changes}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", choices=[*PARTS, "all"], nargs="?", default="all")
    parser.add_argument("--check", action="store_true", help="check the selected results against expected.json")
    args = parser.parse_args()
    # A missing or malformed file must raise an error, never produce an empty list.
    data = json.loads((HERE / "contracts.json").read_text(encoding="utf-8"))
    actual = {key: run(data) for key, run in PARTS.items() if args.part in (key, "all")}
    if args.check:
        expected = json.loads((HERE / "expected.json").read_text(encoding="utf-8"))
        if args.part != "all":
            expected = {args.part: expected[args.part]}
        if expected != actual:
            raise SystemExit(f"Chapter 3 differs from the expected answer for {args.part}: {actual}")
    print(json.dumps(actual, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
