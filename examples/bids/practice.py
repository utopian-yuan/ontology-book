"""第七篇固定摘录的复验。每次从本袋截取当日可见件，交接题的输出分开。"""
from copy import deepcopy
from itertools import combinations
import json
import re
import sqlite3

import issue
from issue import record, raw
from score import FIRM, projects, candidates, audit, read_draft, signed_line


def seen(bag, day=None):
    now = f"2027-03-{day:02d}" if day else issue.CUTOFF[bag]
    assert now <= issue.CUTOFF[bag]
    return {d for d in issue.PACKS[bag]["originals"] if record(d)[1] <= now}


def qualified(docs, on="2027-03-31"):
    assert "截止日有效的本企业 QX" in raw("Z2") and "Z2" in docs
    for d in sorted(docs & {"Q-1", "Q-2"}):
        s = raw(d)
        start, end = re.search(r"从 ([0-9-]+) [至到] ([0-9-]+)", s).groups()
        if FIRM in s and start <= on <= end:
            return d
    return "未见覆盖截止日的有效证明"


def approved(docs):
    if "X2" not in docs:
        return set()
    f = record("X2")[2]
    assert "仅本包、澄川数科、拟派林浩然" in f["用途"] and "对外提交另批" in f["范围"]
    allows = set(re.findall(r"\b[A-Z]+(?:-[A-Z0-9]+)?\b", f["批准的材料清单"]))
    if "X2-B" in docs and "核准 QD-B 版 1 用于公共数据标" in raw("X2-B"):
        allows.add("QD-B")
    return {k for k in allows & docs if "**　版次 1　" in raw(k)}


def menu(docs, person="林浩然"):
    """按规定格式编齐时的测算。一个组合中缺单独清单的行不计分，另行指出提交风险。"""
    assert person == "林浩然" and "Z2" in docs
    allow, facts = approved(docs), projects(docs)
    amended = "Z2-G1" in docs
    eligible, leads, incomplete = set(), set(), set()
    for k in candidates("Z2", data=facts):
        p = facts[k]
        if not {p["contract"], p["report"]} <= allow:
            continue
        eligible.add(k)
        if amended and p["kind"] == "综合":
            q = "QD-" + k
            if q not in allow or not signed_line(p["contract"], p["report"]):
                incomplete.add(k)
        rm = "RM-" + k
        if (rm in allow and p["lead"] == person
                and "依据合同 " + p["contract"] in raw(rm)
                and f"任命{person}担任本项目负责人" in raw(rm)):
            leads.add(k)
    scores = {}
    for a, b in combinations(sorted(eligible), 2):
        valid = {a, b} - incomplete
        scores[a + b] = (3 * len(valid), 2 if leads & valid else 0)
    return scores


def frozen():
    # 教育标的独立回归，不给新标传入授权、企业候选或评分。
    snapshot = json.loads(issue.read("z1-archive.json"))
    assert not snapshot["authority"]
    assert [audit(read_draft(d))["total"] for d in snapshot["baseline"]] == snapshot["totals"] == [6, 4, 6]


def start():
    docs = seen("04")
    assert len(docs) == 36
    s = record("Z2")[2]
    assert len({k[:3] for k in s if k.startswith("第")}) == 8
    assert all(any(name in k for k in s) for name in ["Q01", "S01", "S02", "T01"])
    assert "Q-SQ" in docs and "Q-2" not in docs and not approved(docs) and not menu(docs)
    assert qualified(docs, "2027-03-05") == "Q-1" and qualified(docs).startswith("未见")
    assert sorted(candidates("Z2", data=projects(docs))) == ["A", "B", "E"]
    print("04 袋，36 件，八章。Q01", qualified(docs), "。待查 A、B、E。准编入 0 件。")
    print("S01 项目，S02 拟派人，T01 技术独审。教育标回看 6、4、6。")


def inspect(docs, draft, version=None):
    assert draft in docs
    rev = "Z2-G1" in docs if version is None else version
    return audit(read_draft(draft), amended=rev, available=docs)


def decide():
    d = seen("05")
    assert qualified(d) == "Q-2" and qualified(d, "2027-03-15") == "Q-1"
    assert qualified(d, "2027-03-16") == "Q-2" and qualified(seen("05", 10)).startswith("未见")
    print("截止日证明", qualified(d), "。方案按 S01、S02 分列", menu(d))
    assert menu(d) == {"AB": (6, 2), "AE": (6, 0), "BE": (6, 2)}
    without = menu(d - {"RM-B"})
    assert without == {k: (6, 0) for k in menu(d)}
    print("另从 05 袋移去 RM-B 后，三组方案", without)
    a = inspect(d, "Z2-W1")
    assert (a["projects"], a["S01"], a["S02"]) == (["A", "B"], 6, 2)
    print("W1 逐行", a["rows"], a["S01"], a["S02"], "已对照拟派页及任职页。")


def correction():
    before = {"AB": (3, 0), "AE": (6, 0), "BE": (3, 0)}
    after = {"AB": (6, 2), "AE": (6, 0), "BE": (6, 2)}
    for bag, day in [("06", 17), ("07", 24), ("07", 25), ("08", 26), ("08", 27), ("08", 31)]:
        docs = seen(bag, day)
        assert ("QD-B" in docs) == (day >= 24)
        assert ("QD-B" in approved(docs)) == (day >= 25)
        assert menu(docs) == (before if day < 25 else after)
        w1 = inspect(docs, "Z2-W1")
        assert w1["total"] == 3 and w1["projects"] == ["A"]
        status = "W2 未见"
        if "Z2-W2" in docs:
            w2 = inspect(docs, "Z2-W2")
            assert w2["total"] == 8 and w2["projects"] == ["A", "B"]
            status = "W2 测算 8，" + ("R2 已复核商务两项" if "R2" in docs else "待复核")
        assert ("Z2-W2" in docs) == (day >= 26) and ("R2" in docs) == (day >= 27)
        print(day, len(docs), "件，W1", w1["total"], status, "方案", menu(docs))
    old, new = [record(k)[2] for k in ("Z2-W1", "Z2-W2")]
    diff = {k for k in old.keys() | new.keys() if old.get(k) != new.get(k)}
    assert diff == {"扉页", "第 3 页 第 2 行", "第 17 页"}
    assert "3、4、15、16、17、24 页" in raw("R2") and "整体终验尚未举行" in raw("ZT-D2")
    print("文字不同处", sorted(diff), "。D 未取得终验。")
    mod = read_draft("Z2-W2")
    mod.pages["17"] = mod.pages["18"]
    replaced = audit(mod, amended=True, available=docs)["total"]
    assert replaced == 3
    mod = read_draft("Z2-W2")
    del mod.pages["24"]
    removed = audit(mod, amended=True, available=docs)["total"]
    assert removed == 6
    print("从 W2 分别另取两份。第 17 页换成第 18 页的内容，确认", replaced, "分。只删第 24 页，确认", removed, "分。")
    # 同一页只改一项。原件在库不能补救稿内的错误。
    for old, replacement in (("云河学院", "启衡装备"), ("QD-B", "QD-E"), ("HT-B", "HT-E"),
                             ("YS-B", "YS-E"), ("数据治理子系统", "校园门户"),
                             ("客户已单独签章", "缺少客户已单独签章的记录")):
        mod = read_draft("Z2-W2")
        assert old in mod.pages["17"]
        mod.pages["17"] = mod.pages["17"].replace(old, replacement)
        result = audit(mod, amended=True, available=docs)
        assert result["projects"] == ["A"] and result["rows"][1]["status"] == "退回"
        assert (result["S01"], result["S02"], result["if_readable"]) == (3, 0, 3)
    print("单改客户、清单号、原约号、终验号、交付项或签章表述，六次均只确认海岚 3 分。")

def second_route():
    """交给共用查询的是同一批人工已核字段，不省掉读页成本。"""
    db = sqlite3.connect(":memory:")
    try:
        db.executescript("""
        CREATE TABLE proof(pid TEXT PRIMARY KEY, mixed INT, has_list INT, lead INT);
        CREATE TABLE pairs(tag TEXT, pid TEXT);
        """)
        for bag in ("05", "06", "07"):
            docs = seen(bag)
            ok = approved(docs)
            people = projects(docs)
            db.execute("DELETE FROM proof")
            db.execute("DELETE FROM pairs")
            for k in sorted(candidates("Z2", data=people)):
                p = people[k]
                assert {p["contract"], p["report"]} <= ok
                q = "QD-" + k
                stamped = (q in ok and p["contract"] in raw(q) and p["report"] in raw(q)
                           and "客户逐页单独签章" in raw(q) and "数据治理" in raw(q))
                appointed = ("RM-" + k in ok and "任命林浩然担任本项目负责人" in raw("RM-" + k)
                             and p["lead"] == "林浩然")
                db.execute("INSERT INTO proof VALUES(?,?,?,?)", (k, p["kind"] == "综合", stamped, appointed))
            for tag in ["AB", "AE", "BE"]:
                db.executemany("INSERT INTO pairs VALUES(?,?)", [(tag, key) for key in tag])
            rows = db.execute("""
            WITH checked AS (
              SELECT tag, lead, (NOT :new OR NOT mixed OR has_list) AS valid
              FROM pairs JOIN proof USING(pid)
            )
            SELECT tag, 3*sum(valid), 2*max(valid AND lead) FROM checked GROUP BY tag
            """, {"new": "Z2-G1" in docs})
            assert {t: (base, plus) for t, base, plus in rows} == menu(docs)
    finally:
        db.close()
    print("共用 SQL 与组合计算，3 袋各 3 组的分项相同。")


def remove_one():
    d = seen("06")
    f = projects(d)
    # 固定从拟派人出发。直达只有任命，下一跳才检查客户履职确认。
    def discover(expand):
        roots = [k for k in "BE" if "任命林浩然担任本项目负责人" in raw("RM-" + k)]
        candidates = ["RM-" + k for k in roots]
        if expand:
            candidates.extend(f[k]["report"] for k in roots)
        return any(v.startswith("YS-") and "项目负责人为林浩然" in raw(v) for v in candidates)

    assert discover(True) and not discover(False)
    assert inspect(d, "Z2-W1")["total"] == 3
    assert inspect(d, "Z2-W1", False)["total"] == 8
    # 第三组固定申请时点，前一版材料清单不变，只误把后来可见的获准清单并入。
    later = seen("07")
    assert sum(menu(seen("07", 24))["AB"]) == 3 and sum(menu(later)["AB"]) == 8
    # 第四组保留澄清与证明形式，故意把“引用存在”当成正文符合。
    changed = read_draft("Z2-W2")
    changed.pages["17"] = changed.pages["18"]
    from unittest.mock import patch
    assert audit(changed, amended=True, available=seen("08"))["total"] == 3
    with patch("score.valid_list", side_effect=lambda text, cid, report: bool(text)):
        assert audit(changed, amended=True, available=seen("08"))["total"] == 8
    assert audit(changed, amended=True, available=seen("08"))["total"] == 3
    # 只在内存中记一笔拟执行意图，没有系统账号、工具调用或业务副本。
    def would_act(check):
        docs = seen("07", 24)
        return int("QD-B" in docs and (not check or "X2-B" in docs))
    assert (would_act(True), would_act(False)) == (0, 1)
    print("逐项关闭。履职证据 找到→漏取。规则 3→8。时间过滤 3→8。正文核查 3→8。模拟意图 0→1。")


def handoff(reveal=False):
    d = seen("09")
    assert not ({"X2", "Z2-W1", "Z2-W2", "TECH"} & d)
    assert qualified(d) == "Q-2" and "仅这个练习副本" in raw("HX")
    first = read_draft("H-W")
    altered = deepcopy(first)
    altered.pages["17"] = None
    missing = deepcopy(first)
    del missing.pages["17"]
    for draft, expected in [(first, (6, 2, 8)), (altered, (3, 0, 8)), (missing, (3, 0, 3))]:
        a = audit(draft, available=d, amended=True)
        assert (a["S01"], a["S02"], a["if_readable"]) == expected
        if reveal:
            print(a)
    bag = {name: data.decode() for name, data in issue.handoff()}
    page25 = bag["档948.md"].split("## 第 25 页")[1].split("## 第 26 页")[0]
    assert "QX-02" in page25 and "2027-03-16" not in page25
    assert "2027-03-16 至 2028-03-15" in bag["档762.md"] and FIRM in bag["档762.md"]
    assert "档498" in bag["档361.md"] and "档498.md" not in bag
    if reveal:
        print("首答核第 3 页两行和第 4 页拟派。变式只遮第 17 页，启衡的 3 分和依赖它的 2 分一同待核。"
              "第三份记录另作删页对照，不能把遮挡理解成已删除。")
        print("第 25 页写了 QX-02。用档224 核简称，向档762（Q-2）核全称与起止日，才知道证明覆盖截止日。"
              "不能说送审稿摘录本身列出了有效期，也不能据此放行整包。")
        print("档361（HX）只准内部核对。档498（TECH）在许可清单上，本袋没有正文。"
              "第 26 页支持有前提的对接计划，不能承诺现场已接通。")


def run(n):
    frozen()
    if n == 36:
        start()
    elif n == 37:
        decide()
    elif n == 38:
        correction()
    elif n == 39:
        second_route()
        remove_one()
        handoff()
        net = (210 - 80) * 30 / 60 - 20
        assert net == 45 and 900 / net == 20
        print("假设净 45 人时/月，人时相抵需 20 月。交接卷回归通过，答案另取。")
    else:
        raise ValueError(n)
    frozen()


if __name__ == "__main__":
    from argparse import ArgumentParser
    cli = ArgumentParser(description="交卷后才查看交接题")
    cli.add_argument("--reveal", action="store_true", required=True, help="另显两次交卷和一次删页的核算")
    handoff(cli.parse_args().reveal)
