"""第 6 章 · 工单 W9 的交接。教学数据只在内存中变更。"""

import argparse
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def read(name):
    return json.loads((HERE / name).read_text(encoding="utf-8"))


def coverage(data):
    # 当天的时间统一为补零的 HH:MM，区间左闭右开。
    lo, hi = data["window"]
    result = {}
    for case, new_start in {"原表": None, **data["changes"]}.items():
        rows = []
        for key, name, role, start, stop in data["W9"]:
            if key == "A2" and new_start is not None:
                start = new_start
            if start >= stop:
                raise ValueError(f"{key} 的起止时间有误")
            rows.append((name, role, start, stop))

        def leads(at):
            return list(dict.fromkeys(name for name, role, a, b in rows
                           if role == "主责" and a <= at < b))

        cuts = {p for row in rows for p in row[2:] if lo < p < hi}
        points = sorted(cuts | {lo, hi})
        errors = []
        for a, b in zip(points, points[1:]):
            names = leads(a)
            if len(names) != 1:
                errors.append([a, b, names])
        result[case] = {"当班": [leads(p) for p in data["at"]], "异常": errors}
    return result


EXERCISES = {
    "coverage": coverage,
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
