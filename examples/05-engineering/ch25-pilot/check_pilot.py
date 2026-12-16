"""第 25 章。仅用本章给出的合成计数和时长复算，时长以毫秒计。"""
import argparse
import json
from fractions import Fraction
from math import ceil
from pathlib import Path


def mix(ordinary, difficult):
    a, b = Fraction(*ordinary), Fraction(*difficult)
    actual = Fraction(ordinary[0] + difficult[0], ordinary[1] + difficult[1])
    return [float(100 * p) for p in (actual, (a + b) / 2, (a + 4 * b) / 5)]


def windows(parts):
    # 三行是互斥的时段，最末一行同时属于三个窗口。
    def counts(rows):
        return sum(row[0] for row in rows), sum(row[1] for row in rows)

    monthly, failures = counts(parts)
    hour, long_bad = counts(parts[-2:])
    five, short_bad = counts(parts[-1:])
    left = monthly // 200 - failures
    long_rate = Fraction(200 * long_bad, hour)
    short_rate = Fraction(200 * short_bad, five)
    if hour < 1000 or five < 100:
        raise ValueError("样本不足，停止扩量并人工核查")
    # 本例已排除越权。false 只表示此时未触发，不代表可以恢复。
    stop = left <= 0 or min(long_rate, short_rate) >= 5
    return [left, float(long_rate), float(short_rate), stop]


def timing(values):
    position = ceil(Fraction(len(values) * 95, 100))
    return [sum(values) / len(values), sorted(values)[position - 1],
            sum(t <= 1000 for t in values)]


def hours(volume, difficult_percent):
    # 6 与 4.5 分钟均为每单实际占用的人工，可并行做其他工作的等待不计。
    difficult = volume * Fraction(difficult_percent, 100)
    saved = volume * Fraction(3, 2) / 60
    upkeep = 8 + (volume * Fraction(1, 10) + difficult * 4) / 60
    net = saved - upkeep
    return [float(net), float(96 / net) if net > 0 else None]


def calculate():
    old = [400] * 18 + [800, 4000]
    new = [300] * 18 + [2400] * 2
    # R1 的内部重试已合并，H 是探针，R3 初判错误，R5 超时。
    cases = [(1800, True), (400, True), (700, False),
             (2000, True), (2100, True), (500, True)]
    good = sum(ms <= 2000 and ok for ms, ok in cases)
    corrected = cases.copy()
    corrected[2] = (700, True)
    first = [(9000, 15), (900, 26), (100, 3)]
    return {
        "mix_percent": [mix((9, 10), (45, 90)), mix((72, 90), (4, 10))],
        "good_requests": [len(cases), good, sum(ms <= 2000 and ok for ms, ok in corrected)],
        "windows": [windows(first), windows(first[:-1] + [(100, 2)])],
        "timing": [timing(group) for group in [old, new, old + new]],
        "hours": [hours(n, p) for n, p in [(2000, 5), (1000, 5), (2000, 20),
                                          (400, 5), (2000, 29)]],
    }

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="与随书答案比较")
    args = parser.parse_args()
    result = calculate()
    if args.check:
        expected = Path(__file__).with_suffix(".json").read_text(encoding="utf-8")
        if result != json.loads(expected):
            raise SystemExit(f"本次结果与参考答案不同 {result!r}")
    print(json.dumps(result, ensure_ascii=False, indent=2))
