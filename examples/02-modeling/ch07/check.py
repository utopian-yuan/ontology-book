"""第 7 章 · 候选与撤回后的书单。教学数据只在内存中变更。"""

import argparse
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def read(name):
    return json.loads((HERE / name).read_text(encoding="utf-8"))


def candidates(data):
    confirmed = set(data["confirmed"])
    names, codes = set(), set()
    for a, (title, code) in data["A"].items():
        for b, (other, stamp) in data["B"].items():
            key = f"{a}-{b}"
            if title == other:
                names.add(key)
            if code and code == stamp:
                codes.add(key)

    def count(pairs):
        return {"送审": sorted(pairs), "找回": len(confirmed & pairs),
                "漏掉": sorted(confirmed - pairs)}

    masked = {pair for pair in codes if not pair.endswith("-B2")}
    return {"所有配对": len(data["A"]) * len(data["B"]),
            "两法重复": sorted(names & codes),
            "只查同名": count(names), "合并": count(names | codes),
            "擦去B2条码": count(names | masked)}


def repairs(data):
    result = {}
    for case, keys in data["cases"].items():
        # 每次只从修复登记出发，不能沿用上次的推导结果。
        reachable = set(data["targets"].values())
        pending = list(reachable)
        while pending:
            item = pending.pop()
            for key in keys:
                endpoints = set(data["links"][key])
                if item in endpoints:
                    pending.extend(endpoints - reachable)
                    reachable.update(endpoints)
        result[case] = [b for b in data["branch"] if b in reachable]
    return result


EXERCISES = {
    "candidates": candidates,
    "repairs": repairs,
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
