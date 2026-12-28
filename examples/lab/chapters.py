"""从本章材料复算一项可观察的差异。人工判断见各章末尾。"""
from pathlib import Path
import json
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "bids"))
from issue import record
import score


def library():
    # 表 1-2。每次改动都从原表开始。
    loans = [(3, 101), (12, 102), (20, 101)]
    stock = {101: "普通本", 102: "普通本"}

    def count(rows, copies):
        used = {code for day, code in rows}
        return {"五月借出次数": len(rows), "借过的条码": sorted(used), "五月借出册数": len(used),
                "借出版本数": len({copies[k] for k in used}), "六月普通本馆藏册数": len(copies)}

    return {"表 1-2": count(loans, stock), "六月添一册": count(loans, {**stock, 103: "普通本"}),
            "另从原表补一次五月借出": count(loans + [(30, 101)], stock)}


def brief():
    draft = score.read_draft("Z1-V2")
    _, title, a, b, _ = draft.rows[2]
    query = score.cited_ids(draft.pages[a], draft.pages[b])
    return {"审标委托": title, "核读位置": f"Z1-V2 第 3 页第 3 行 → 第 {a}、{b} 页",
            "商务交稿所引合同": query["contract"], "验收所据合同": query["basis"],
            "请商务补查": "两处依据不同，退给编制人核页" if query["contract"] != query["basis"] else "继续核范围与签署",
            "请交付与档案分别查证": ["客户验收的工程及日期", "签署件的版次、归档和使用范围"],
            "仅看本稿无法断言": "另一份报告从未签发"}


def vocabulary():
    def fact(code, column):
        return record(code)[2][column]
    return {"咨询 C": [fact("HT-C", "第 2 页　第 2.2 条"), fact("YS-C", "第 1 页　验收对象"),
                     fact("YS-C", "第 2 页　验收结论")],
            "建设 D": [fact("HT-D", "第 2 页　第 2.1 条"), fact("UP-D", "运行状态"), fact("ZT-D1", "签认")],
            "建设 B": [fact("HT-B", "第 2 页　第 2.1 条"), fact("YS-B", "第 2 页　验收结论")],
            "请标记": "对照同一行的几段原文，分别圈出交付物和已通过的范围。"}


def appointments():
    result = {}
    for code in ("RM-B", "RM-E"):
        evidence = record(code)[2]
        line = evidence["任命事项"]
        project = evidence["登记"].split()[1]
        person = re.search(r"任命(.+?)担任本项目负责人", line)[1]
        result[project] = {"人": "林浩然", "角色": "负责人" if person == "林浩然" else
                           ("模块实施成员" if "林浩然为数据治理模块实施成员" in line else "待查"),
                           "负责人": person, "起日": re.search(r"自 (\S+) 起", line)[1],
                           "期限": evidence["任职期限"], "依据": code}
    return result


def identity():
    scan = record("SM-B2")[2]["扫描登记"]
    links = {"YS-B": "YS-B", "SM-B2": re.search(r"纸本 (YS-\w+)", scan)[1]}
    names = record("MAP-E")[2]
    vendor = record("HT-F")[2]["登记"].partition("承接方为")[2].rstrip("。")
    return {"两次取件": links, "不同报告数": len(set(links.values())),
            "启衡的来源与名称": names, "另一主体": vendor, "与投标人同名": vendor == score.FIRM,
            "撤销复扫映射后": {"已定位原件": links["YS-B"], "待核扫描": scan}}


def workflow(chapter):
    # 教学库独立于正式稿。目标端的回执不能替代审标人的签认。
    from actions import Target, propose
    target = Target()
    p = propose()
    try:
        target.authorize(p)
        before = target.count()
        receipt = target.execute(p)
        result = {"本地请求号": p.key, "已授权未执行时的副本数": before,
                  "新稿": receipt[0], "执行后的副本数": target.count(), "独立复核": "本次未取得"}
        if chapter == 31:
            found = target.status(p)
            target.reread(p, found)
            result.update({"按原请求找回": found == receipt, "重读差异": p.page,
                           "收件证据": "未取得", "范围": "本地模拟，不接入厂商服务"})
        else:
            result["已授权的范围"] = record("J1")[2]["授权范围"]
        return result
    finally:
        target.close()


def modules():
    original = score.audit(score.read_draft("Z1-V3"))

    def cap(projects):
        count = 2 * len(set(projects))
        return {"项目": projects, "原始分": count, "上限 6": min(count, 6), "假设上限 4": min(count, 4)}

    items = original["projects"]
    return {"项目定义保持不变": cap(items), "只取前两项": cap(items[:2]),
            "原授权用途": record("X1")[2]["限制"]}


def lesson(number):
    if number in (10, 31):
        return workflow(number)
    return {1: library, 5: brief, 6: vocabulary, 7: appointments, 8: identity, 11: modules}[number]()


if __name__ == "__main__":
    print(json.dumps(lesson(int(sys.argv[1])), ensure_ascii=False, indent=2))
