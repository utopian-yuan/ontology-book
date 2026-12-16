"""Chapter 4. Replay independent teaching cases from local files, without a network."""

from __future__ import annotations

import argparse
import json
from copy import deepcopy
from datetime import datetime, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
MORNING = "上午"
REFERENCE = {"question": "读者", "map": "reserved_for"}


def snapshot(data, name=MORNING):
    """Start every variant from the same four rows. Noon is a separate experiment."""
    saved = data["snapshots"]
    base = deepcopy(saved[MORNING])
    ids = [row["id"] for row in base["copies"]]
    if len(set(ids)) != len(ids):
        raise ValueError("重复册号")
    by_id = {row["id"]: row for row in base["copies"]}
    base["as_of"] = saved[name]["as_of"]
    for change in saved[name].get("changes", []):
        if time.fromisoformat(change["at"]) <= time.fromisoformat(base["as_of"]):
            by_id[change["id"]]["status"] = change["status"]
    return base


def active(hold, when, *, strict=False):
    left = time.fromisoformat(hold["start"])
    right = time.fromisoformat(hold["end"])
    now = time.fromisoformat(when)
    return (left < now if strict else left <= now) and now < right


def judge(row, hold, at, version, reader, *, strict=False):
    status = row["status"]
    if status == "A":
        return "可借", "在架可借"
    if status == "O":
        return "排除", "已借出"
    if status != "H":
        return "待核", "状态未确认"
    if version["question"] == "馆员":
        return "待核", "预约未纳入"
    if not hold or row.get("hold") != hold["id"] or hold["copy"] != row["id"]:
        return "待核", "缺对应预约单"
    if not active(hold, at, strict=strict):
        return "待核", "缺该时刻的流通状态"
    owner = hold[version["map"]]
    if not owner:
        return "待核", "缺预约人"
    if owner == reader:
        return "可借", "本人预约"
    return "排除", "他人预约"


def query(data, snap, reader=None, version=REFERENCE):
    if version["question"] == "读者" and reader not in data["eligible"]:
        raise ValueError("需要已确认资格的读者")
    out = {"可借": [], "排除": [], "待核": {}}
    for row in snap["copies"]:
        answer, reason = judge(row, snap["reservation"], snap["as_of"], version, reader)
        if answer == "待核":
            out[answer][row["id"]] = reason
        else:
            out[answer].append(row["id"])
    return out


def rounds(data):
    snap = snapshot(data)
    answers = {"第一轮": query(data, snap, version=data["versions"]["1.0"])}
    for reader in data["eligible"][:2]:
        answers[reader] = query(data, snap, reader)
    snap["reservation"]["reserved_for"] = None
    for reader in data["eligible"][:2]:
        answers["遮住预约人后" + reader] = query(data, snap, reader)
    return answers


def noon(data):
    morning = snapshot(data)
    hold = morning["reservation"]
    report = {"预约有效": {at: active(hold, at) for at in ("08:59", "09:00", "11:59", "12:00")}}
    # Isolate the reservation period. The four explicit time probes do not borrow a
    # future circulation row to decide book status at 08:59.
    for row in data["boundary_status"]:
        at = row["at"]
        report[at] = {
            "含起点": judge(row, hold, at, REFERENCE, "R01")[0],
            "误用严格大于": judge(row, hold, at, REFERENCE, "R01", strict=True)[0],
        }
    morning["as_of"] = "12:00"
    for key, snap in [("仅有上午记录", morning), ("正午另有在架记录", snapshot(data, "正午独立试验"))]:
        report[key] = {r: query(data, snap, r) for r in data["eligible"][:2]}
    return report


def release(data):
    # Plan and observed configurations are separate teaching inputs.
    snap = snapshot(data)
    receipts = {}
    for item in data["observed"]:
        entry, at = item["entry"], item["at"]
        planned = datetime.fromisoformat(data["switch_plan"][entry])
        opened = datetime.fromisoformat(data["date"] + " " + at)
        version = item["version"]
        answer = query(data, snap, "R01", data["versions"][version])
        receipts[at + " " + entry] = {
            "所查时刻": snap["as_of"], "计划版本": "2.0" if opened >= planned else "1.0",
            "读到版本": version, **answer,
        }
    return receipts


def identity(data):
    snap = snapshot(data)
    hold = snap["reservation"]
    original_agent = hold["entered_by"]
    result = {}
    for case, agent in [("本人办理", hold["reserved_for"]), ("请人代办", original_agent)]:
        hold["entered_by"] = agent
        result[case] = {}
        for number in ("2.0", "2.1"):
            version = data["versions"][number]
            row = next(r for r in snap["copies"] if r["id"] == hold["copy"])
            result[case][number] = {
                "取作预约人的值": hold[version["map"]],
                **{reader: judge(row, hold, snap["as_of"], version, reader)[0] for reader in data["eligible"]},
            }
    return result


def restore(data):
    result = {}
    for version in ("1.0", "2.1"):
        for name in (MORNING, "归还后"):
            snap = snapshot(data, name)
            result[version + " " + snap["as_of"]] = query(data, snap, "R01", data["versions"][version])
    return result


TESTS = {"rounds": rounds, "noon": noon, "release": release, "identity": identity, "restore": restore}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=[*TESTS, "all"], default="all", nargs="?")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    data = json.loads((HERE / "library.json").read_text(encoding="utf-8"))
    results = {key: test(data) for key, test in TESTS.items() if args.case in ("all", key)}
    if args.check:
        expected = json.loads((HERE / "expected.json").read_text(encoding="utf-8"))
        for key, answer in results.items():
            if answer != expected[key]:
                raise SystemExit(f"第 4 章 {key} 与预期不同，请对照 expected.json 核对。实际结果为 {answer}")
    print(json.dumps(results, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
