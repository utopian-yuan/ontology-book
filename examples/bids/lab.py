"""《本体工程》投标案例。默认只读随书的合成材料，复算后核对书中预期。"""
from argparse import ArgumentParser
from importlib import import_module
import re
import sys

import issue

sys.dont_write_bytecode = True


def replay(day, omit=()):
    """只在每日收盘时查询。没有时分的记录不能回答当天上午几点可以取得。"""
    now = f"2026-09-{day:02d}"
    visible = {k: issue.record(k)[2] for k in ("EV-E", "YS-E", "GD-E", "X1")
               if k not in omit and issue.record(k)[1] <= now}
    report = visible.get("YS-E", {})
    source = "未见"
    if "整体通过" in visible.get("EV-E", {}).get("第 4 项", ""):
        source = "EV-E"
    if "最终验收通过" in report.get("第 2 页　验收结论", "") and "签署状态齐全" in report.get("第 2 页　签署栏", ""):
        source = "YS-E"
    archive = visible.get("GD-E", {}).get("批次 09-25", "")
    same_copy = source == "YS-E" and "YS-E" in archive and "签署版 1" in archive
    approval = visible.get("X1", {})
    scope = approval.get("批准范围", "")
    approved = (all(k in scope for k in ("小周", "教育标本包", "签署版 1"))
                and "YS-E" in re.findall(r"[A-Z0-9-]+", approval.get("批准的材料清单", ""))
                and "仅准编制与内部审查" in approval.get("限制", ""))
    return source, same_copy, same_copy and approved


def timeline():
    days = [21, 24, 25]
    print("日终　交付结论依据　商务正式档案可取　本包内部编制可用")
    actual = [replay(d) for d in days]
    for day, row in zip(days, actual):
        print(day, *row, sep="　")
    assert actual == [("EV-E", False, False), ("YS-E", False, False), ("YS-E", True, True)]
    for key in ["GD-E", "X1"]:
        assert [replay(d, {key}) for d in days[:2]] == actual[:2]
        changed = replay(25, {key})
        assert changed == ("YS-E", key == "X1", False)
        print("拿掉", key, "，21 日和 24 日不变，25 日", *changed)


def run(n):
    print(f"第 {n} 章")
    if n == 9:
        timeline()
        return
    module = next(name for last, name in [(4, "score"), (17, "formal"), (23, "knowledge"),
                                            (29, "assistant_demo"), (35, "operations"), (39, "practice")]
                  if n <= last)
    import_module(module).run(n)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("chapter", help="输入章号复算，all 运行所有固定实验")
    arg = parser.parse_args().chapter
    chapters = [4, 9, *range(12, 31), *range(32, 40)]
    if arg == "all":
        issue.check()
        for number in chapters:
            run(number)
    elif arg.isdigit() and int(arg) in chapters:
        run(int(arg))
    else:
        parser.error("固定实验章号 " + ", ".join(map(str, chapters)))
