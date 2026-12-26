"""固定格式的练习摘录。事实登记和审稿分开，实际得分仅依本稿相应页与所给口径。"""
from dataclasses import asdict, dataclass
from copy import deepcopy
import re

from issue import raw, record, PACKS

FIRM = "澄川数字技术有限公司"
# 以下是人读过原件后登记的建设分类。只凭标题或“治理”二字不能判定。
TYPES = dict(zip("ABCDEFG", ["独立", "综合", "咨询", "独立", "综合", "独立", "其他"], strict=True))
WINDOW = {"Z1": ("2023-10-01", "2026-09-30"), "Z2": ("2024-04-01", "2027-03-31")}


def projects(available=None):
    facts = {}
    for k, kind in TYPES.items():
        contract = "HT-" + k
        if available is not None and contract not in available:
            continue
        at, _, c = record(contract)
        pid, title, buyer, vendor = re.fullmatch(
            r"项目 (\S+)　(.+?)。委托方为(.+?)，承接方为(.+?)。", c["登记"]).groups()
        assert ("合同号 " + contract + "。") in c["第 1 页　合同首页"]
        facts[k] = dict(key=k, id=pid, title=title, buyer=buyer, vendor=vendor, kind=kind,
                        contract=contract, start=at, final=None, lead=None, report=None)
    for doc in PACKS["03"]["originals"]:
        if not doc.startswith("YS-") or (available is not None and doc not in available):
            continue
        _, _, f = record(doc)
        contract = re.search(r"依据合同 (HT-\w+)", f["第 1 页　验收对象"])[1]
        p, = [p for p in facts.values() if p["contract"] == contract]
        assert p["id"] in f["登记"] and p["vendor"] in f["登记"]
        decision = f["第 2 页　验收结论"]
        final = re.search(r"于 ([0-9-]+) 最终验收通过", decision)[1]
        lead = re.search(r"负责人为(.+?)。", decision)
        p.update(final=final, report=doc, lead=lead[1] if lead else None)
    return facts


def candidates(bid, *, link="id", vendor=FIRM, data=None):
    """课堂对照可故意把验收关联条件改成客户相同，保留被带过来的报告号。"""
    facts = data if data is not None else projects()
    start, stop = WINDOW[bid]
    rows = {}
    for k, p in facts.items():
        if p["vendor"] != vendor or p["kind"] not in ("独立", "综合"):
            continue
        refs = [other["report"] for other in facts.values()
                if other[link] == p[link] and other["final"] and start <= other["final"] <= stop]
        if refs:
            rows[k] = refs
    return rows


@dataclass
class Draft:
    name: str
    rows: list
    pages: dict


def read_draft(code, fields=None):
    if fields is None:
        fields = record(code)[2]
    entries, pages = [], {}
    for label, text in fields.items():
        row = re.fullmatch(r"第 3 页 第 (\d+) 行", label)
        if row:
            m = re.fullmatch(r"(.+?)。合同见第 (\d+) 页，验收见第 (\d+) 页(?:，独立清单见第 (\d+) 页)?。", text)
            if not m:
                raise ValueError(label + "不符合本练习的页码写法")
            entries.append((row[1], *m.groups()))
        elif part := re.match(r"第 (\d+) 页", label):
            assert part[1] not in pages
            pages[part[1]] = text
    if not entries:
        raise ValueError("未取得业绩表，不能按零分处理")
    return Draft(code, entries, pages)


@dataclass(frozen=True)
class Finding:
    row: str
    project: str
    refs: str
    status: str
    reason: str


def covered(contract, report, project):
    """仅核本批人工选定的建设条款和验收段。标题、相似词与其他页都不能代替正文。"""
    clauses = {"A": "主数据、元数据和资产目录模块已部署。",
               "B": "数据治理子系统的数据标准、质量管理、数据资产管理三项测试通过。",
               "E": "主数据治理系统完成三类主数据的一致性校核。"}
    k = project["key"]
    if k not in clauses or not project["report"]:
        return False
    scope = record(project["contract"])[2]["第 2 页　第 2.1 条"]
    acceptance = record(project["report"])[2]["第 1 页　验收对象"]
    # 先切出实际页内的两段，原件只作比对。副本 SM-B2 仍沿用来源 YS-B。
    actual_scope = contract.partition(FIRM + "。")[2].partition("双方签署。")[0]
    actual_acceptance = report.partition(FIRM + "。")[2].partition("本合同范围于 ")[0]
    return (actual_scope == scope and "数据治理" in scope
            and actual_acceptance == acceptance and clauses[k] in actual_acceptance
            and f"，来源 {project['report']}。" in report)


def signed_line(cid, report):
    """对本批两种综合项目分别核准原件的主体、建设内容、终验及签章。"""
    customers = {"HT-B": ("云河学院", "一期第 4 项数据治理子系统"),
                 "HT-E": ("启衡装备", "主数据治理系统")}
    if cid not in customers or report != "YS-" + cid[3:]:
        return None
    customer, system = customers[cid]
    q = record("QD-" + cid[3:])[2]
    line = q["清单第 1 行"]
    if (q["单独签章栏"] == "本清单由客户逐页单独签章，标记齐全（教学模拟）。"
            and q["登记"] == record(cid)[2]["登记"]
            and line.startswith(f"{customer}确认 {cid} 实际交付包括{system}，")
            and line.endswith(f"。对应整体验收见 {report}。")):
        return line
    return None


def valid_list(text, cid, report):
    line = signed_line(cid, report)
    return bool(line) and text == f"QD-{cid[3:]}。{line}客户已单独签章（模拟）。"


def audit(draft, *, amended=False, facts=None, available=None):
    """只读当前稿本。登记表用于认人、认项目，不给正文中未引用的证明补页。"""
    z1 = draft.name.startswith("Z1-")
    if not z1 and len(draft.rows) > 2:
        raise ValueError("超两项，退回选择")
    if len(set(r[0] for r in draft.rows)) != len(draft.rows):
        raise ValueError("同一稿件行号重复")
    left, right = WINDOW["Z1" if z1 else "Z2"]
    data = projects(available) if facts is None else facts
    pages = draft.pages
    findings, accepted, pending = [], set(), set()
    for line, title, a, b, c in draft.rows:
        matches = [p for p in data.values() if p["title"] == title]
        refs = "/".join(x for x in (a, b, c) if x)
        if len(matches) != 1:
            findings.append(Finding(line, "?", refs, "待核", "项目名称不能唯一定位"))
            continue
        p, = matches
        k, cid = p["key"], p["contract"]
        def flag(status, why):
            findings.append(Finding(line, k, refs, status, why))
            if status == "待核":
                pending.add(k)
        contract, report = pages.get(a), pages.get(b)
        if a not in pages or b not in pages:
            flag("退回", "核全卷内页后未找到所引页")
            continue
        if not contract or not report or "本页影像无法辨认" in contract + report:
            flag("待核", "合同或报告页不可读")
            continue
        if (not contract.startswith(f"{cid}，{p['id']}。签约方为{p['buyer']}与{FIRM}。")
                or not contract.endswith("双方签署。")):
            flag("退回", "合同身份、主体或签署不符")
            continue
        if not all(s in report for s in [p["id"], "依据合同 " + cid + "。", p["buyer"], FIRM]):
            flag("退回", "报告对象不符，实见" + report.partition("依据合同 ")[2].partition("。")[0])
            continue
        when = re.search(r"于 ([0-9-]+) 最终验收通过", report)
        if not when or not report.endswith("。签署页齐全。"):
            flag("待核", "未取得终验通过日或签署")
            continue
        if not left <= when[1] <= right:
            flag("退回", "终验日不在本包区间")
            continue
        # 本批节选中，A 的验收对象以各模块列示，B、E 另核具体子系统。
        if (p["kind"] not in ("独立", "综合") or p["vendor"] != FIRM
                or not covered(contract, report, p)):
            flag("退回", "建设、实施或验收范围不足")
            continue
        if not z1 and amended and p["kind"] == "综合":
            if not c:
                flag("退回", "未引独立清单")
                continue
            if c not in pages:
                flag("退回", "本卷缺少所引清单页")
                continue
            if not pages.get(c) or "本页影像无法辨认" in pages[c]:
                flag("待核", "所引清单不可读")
                continue
            if available is not None and "QD-" + k not in available:
                flag("待核", "本次未取得清单原件，无法核对卷内文字")
                continue
            if not valid_list(pages[c], cid, p["report"]):
                flag("退回", "清单主体、内容或独立签章不足")
                continue
        if k in accepted:
            flag("重复", "同一项目只计一次")
        else:
            flag("确认", "本行证据相符")
            accepted.add(k)

    def personnel(keys):
        if z1:
            return 0
        m = re.fullmatch(r"拟派(.+?)。项目负责人经历见第 (\d+) 页。", pages.get("4", "") or "")
        if not m:
            return 0
        leader, location = m.groups()
        proof = pages.get(location, "") or ""
        for k in keys:
            p = data[k]
            if available is not None and "RM-" + k not in available:
                continue
            if (p["lead"] == leader and
                    f"RM-{k} 任命{leader}为 {p['contract']} 的项目负责人" in proof and
                    f"{p['report']} 客户确认其实际履职" in proof and
                    f"任命{leader}担任本项目负责人" in raw("RM-" + k) and
                    any(f"项目负责人为{leader}。" in (pages.get(b) or "") for _, title, _, b, _ in draft.rows
                        if title == p["title"])):
                return 2
        return 0

    def enterprise(keys):
        return min(6, (2 if z1 else 3) * len(keys))
    base, bonus = enterprise(accepted), personnel(accepted)
    possible = accepted | pending
    return dict(draft=draft.name, rule="Z1-S01" if z1 else ("Z2-G1" if amended else "Z2"),
                rows=[asdict(row) for row in findings], projects=sorted(accepted),
                S01=base, S02=bonus, total=base + bonus,
                if_readable=enterprise(possible) + personnel(possible))


def education():
    from issue import HERE
    values = []
    for code in ["Z1-V1", "Z1-V2", "Z1-V3"]:
        score = audit(read_draft(code))
        values.append(score["total"])
        print(code, score["total"], [(r["row"], r["refs"], r["status"], r["reason"]) for r in score["rows"]])
    assert values == [6, 4, 6]
    # 只替换验收范围，标题、项目号、终验日期和签署不动。
    consultation = read_draft("Z1-V1")
    section = record("YS-A")[2]["第 1 页　验收对象"]
    consultation.pages["11"] = consultation.pages["11"].replace(section, "依据合同 HT-A。仅完成接口咨询。")
    assert audit(consultation)["projects"] == ["B", "E"]
    original = read_draft("Z1-V1")
    changed = deepcopy(original)
    changed.pages["16"], changed.pages["21"] = changed.pages["21"], changed.pages["16"]
    assert audit(changed)["projects"] == ["A"]
    original.pages["21"] = None
    blur = audit(original)
    assert (blur["total"], blur["if_readable"]) == (4, 6)
    for exercise, value, upper in [("试卷甲", 2, 2), ("试卷乙", 4, 6)]:
        text = (HERE / "sheets" / "另行试做" / exercise / "送审稿摘录.md").read_text(encoding="utf-8")
        fields = dict(z.strip().split("\n\n", 1) for z in text.split("\n## ")[1:])
        result = audit(read_draft("Z1-" + exercise, fields))
        assert (result["total"], result["if_readable"]) == (value, upper)
    print("互换两页确认 2 分。另从原稿遮住第 21 页，确认 4 分，读清且相符时可到 6 分。")


def run(n):
    assert n == 4
    education()
