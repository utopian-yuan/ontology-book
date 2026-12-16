"""第 10 章 · 复用记录与名单对照。教学数据只在内存中变更。"""

import argparse
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def read(name):
    return json.loads((HERE / name).read_text(encoding="utf-8"))


def units(data):
    from decimal import Decimal

    pascals = {}
    for key, (number, unit) in data["records"].items():
        if unit is None:
            pascals[key] = None
            continue
        value = Decimal(number) * data["Pa"][unit]
        if value != value.to_integral_value():
            raise ValueError("本题按整帕核对")
        pascals[key] = int(value)
    gauge = pascals["U2"] - data["atmosphereKPa"] * data["Pa"]["KiloPA"]
    return {"换算为帕": pascals, "U2改为绝压后折回表压": gauge,
            "相差帕数": abs(pascals["U1"] - gauge)}


def changes(data):
    # 仅处理本例的类型登记和子类包含。保留从原始类型开始的到达次序。
    def reachable(first, links):
        found = [first]
        for item in found:
            for child, parent in links:
                if item == child and parent not in found:
                    found.append(parent)
        return found

    def equipment(keys):
        return reachable("EQ-17", [data["clauses"][k] for k in keys])[1:]

    def members(links):
        labels = {k: reachable(v, links) for k, v in data["types"].items()}
        return [[k for k in labels if label in labels[k]] for label in ["保护", "修复"]]

    forward = [("修复", "保护")]
    both = forward + [("保护", "修复")]
    old, new = data["old"], data["new"]
    return {"旧版独有": sorted(set(old) - set(new)),
            "新版独有": sorted(set(new) - set(old)),
            "旧类型": equipment(old), "新类型": equipment(new),
            "保护与修复名单": {"无映射": members([]), "单向": members(forward),
                             "等价": members(both)}}


EXERCISES = {
    "units": units,
    "changes": changes,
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
