"""Small synthetic exercises. Do not import graph dependencies for paper/stdlib tasks."""
from copy import deepcopy
from fractions import Fraction
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
BIDS = HERE.parent / "bids"
sys.path.insert(0, str(BIDS))
sys.path.insert(0, str(HERE.parent / "practice"))

import enterprise
import replay
import score


def draft_fields(text):
    fields = [part.strip().split("\n\n", 1) for part in text.split("\n## ")[1:]]
    pages = {}
    for title, body in fields:
        if title in pages:
            raise ValueError(f"{title}重复，请核对副本")
        pages[title] = body
    return pages


def education(names=("V2", "V1", "V3", "试卷甲", "试卷乙"), copy=None):
    """只打开指定稿。初审可以换上读者自己的 V2 副本。"""
    records = {}
    for name in names:
        if copy is not None:
            text = copy.read_text(encoding="utf-8")
            fields = draft_fields(text)
            original = score.raw("Z1-V2")
            if (text.partition("\n## ")[0] != original.partition("\n## ")[0]
                    or fields.get("扉页") != draft_fields(original)["扉页"]):
                raise ValueError("副本仅可改变 V2 的申报和证明页，请保留原有稿号、核读日和扉页投标人")
            draft = score.read_draft("Z1-V2", fields)
            if [r[0] for r in draft.rows] != ["1", "2", "3"]:
                raise ValueError("请保留第 3 页的三行申报，缺件时只改相应的证明页")
        elif name.startswith("V"):
            draft = score.read_draft("Z1-" + name)
        else:
            text = (BIDS / "sheets" / "另行试做" / name / "送审稿摘录.md").read_text(encoding="utf-8")
            draft = score.read_draft("Z1-" + name, draft_fields(text))
        report = score.audit(draft)
        records[name] = dict(rows=[
            dict(title=row[1], pages=[{"n": n, "text": draft.pages.get(n)} for n in row[2:4]],
                 status=finding["status"], reason=finding["reason"])
            for row, finding in zip(draft.rows, report["rows"], strict=True)
        ], points=report["S01"], upper=report["if_readable"])
    return records


def review(stage, copy=None):
    if stage == "02b2":
        fields = score.record("R1")[2]
        return {"复核记录 R1": {k: fields[k] for k in ("结果", "范围")}}
    if stage == "02a":
        current = score.read_draft("Z1-V2")
        earlier = score.read_draft("Z1-V1")
        originals = {key: score.record(key)[2] for key in ("HT-E", "YS-E", "YS-B")}
        return {"档案核验": {
            "原合同": originals["HT-E"]["登记"], "终验原件": originals["YS-E"]["登记"],
            "前稿所据": score.cited_ids(earlier.pages["20"], earlier.pages["21"])["basis"],
            "本稿所据": score.cited_ids(current.pages["20"], current.pages["21"])["basis"],
            "本稿验收段与哪份原件相符": [k for k in ("YS-B", "YS-E")
                if originals[k]["第 1 页　验收对象"] in current.pages["21"]],
            "更正委托 J1": score.record("J1")[2]["授权范围"],
            "用途边界 X1": score.record("X1")[2]["限制"],
            "请手工核对": "把经办人、基准稿、待更正页、保留页及预计分值写在同一张预期单上。"
                        "按第 4 章 4.7 节核对后再领 02b1。"}}
    names = {"01": ("V2",), "02b1": ("V3",), "试卷甲": ("试卷甲",), "试卷乙": ("试卷乙",)}
    result = {}
    for name, report in education(names[stage], copy).items():
        rows = []
        for row in report["rows"]:
            c, r = row["pages"]
            ids = score.cited_ids(c["text"], r["text"])
            rows.append({"合同页 / 验收页": c["n"] + " / " + r["n"],
                         "合同号 / 报告依据": (ids["contract"] or "？") + " / " + (ids["basis"] or "？"),
                         "立项号 / 报告项目": (ids["project"] or "？") + " / " + (ids["target"] or "？"),
                         "判断": row["status"], "依据": row["reason"]})
        result[name + (" 练习副本" if copy else "")] = {
            "逐行核对": rows, "确认分": report["points"], "待核项补齐且相符时的上限": report["upper"]}
    return result


def invoice(data):
    """One contract, one stage, positive integral yuan, one line per work package."""
    def identifiers(record, label, keys):
        if not isinstance(record, dict):
            raise ValueError(f"{label}须为对象")
        for key in keys:
            value = record.get(key)
            if not isinstance(value, str) or not value or value != value.strip():
                raise ValueError(f"{label}的{key}须为非空文本且首尾不能有空白")

    def amount(value, label):
        if type(value) is not int or value <= 0:
            raise ValueError(f"{label}须为正整数元")

    identifiers(data, "发票", ("合同", "本期节点"))
    amount(data.get("票面金额"), "票面金额")
    if data.get("结算方式") not in ("分项", "整体"):
        raise ValueError("结算方式须为分项或整体")
    lines, receipts = data.get("发票行"), data.get("验收单")
    if not isinstance(lines, list) or not lines:
        raise ValueError("发票行须为非空数组")
    if not isinstance(receipts, list):
        raise ValueError("验收单须为数组，缺证时请填 []")
    for i, line in enumerate(lines, 1):
        identifiers(line, f"发票行 {i}", ("行", "工作包"))
        amount(line.get("金额"), f"发票行 {i} 的金额")
    for i, receipt in enumerate(receipts, 1):
        identifiers(receipt, f"验收单 {i}", ("合同", "节点", "工作包", "单号"))
        if type(receipt.get("有效")) is not bool:
            raise ValueError(f"验收单 {i} 的有效字段须为布尔值 true 或 false")
    for rows, key in ((lines, "行"), (lines, "工作包"), (receipts, "单号")):
        if len({row[key] for row in rows}) != len(rows):
            raise ValueError(f"{key}重复，请核对原始记录")
    if sum(line["金额"] for line in lines) != data["票面金额"]:
        raise ValueError("发票行合计与票面金额不符")
    matches = {}
    amounts = []
    for line in lines:
        matches[line["行"]] = [r["单号"] for r in receipts if r["有效"] is True and
                              (r["合同"], r["节点"], r["工作包"]) ==
                              (data["合同"], data["本期节点"], line["工作包"])]
        amounts.append((line["金额"], bool(matches[line["行"]])))
    proposed = replay.submit(amounts, data["结算方式"] == "分项")
    return {"逐行有效凭证": matches, "缺证行": [k for k, v in matches.items() if not v],
            "可送审金额（元）": proposed or "待复核", "是否已支付": "未查资金回执"}


def invoices():
    base = json.loads((HERE / "invoice.json").read_text(encoding="utf-8"))
    other = deepcopy(base)
    other["验收单"][0]["合同"] = "教合-10"
    both = deepcopy(base)
    both["验收单"].append(dict(both["验收单"][0], 单号="验-18", 工作包="包乙"))
    return {"分项": invoice(base), "只改整体": invoice(dict(base, 结算方式="整体")),
            "同名包换合同": invoice(other), "补齐第二份": invoice(both)}


def trace():
    """Observe the same extraction through a source defect and a mistaken publication."""
    import reading
    from rdflib import Graph, Namespace, Literal

    source = next(row for row in reading.candidates()
                  if row["doc"] == "YS-B" and row["field"] == "终验通过日")
    text = next(content for doc, key, content, _, _ in reading.blocks()
                if (doc, key) == (source["doc"], source["key"]))
    pid = score.projects()["B"]
    assert source["doc"] == pid["report"]
    ex = Namespace("https://example.org/bid/")
    # One field only. The reviewer compares the date to the linked original.
    result = {}
    for label, change, approved in [
        ("原件", {}, True), ("位置左移", {"start": source["start"] - 1}, True),
        ("值抄错", {"value": "2025-08-23"}, True), ("未批准", {}, False),
    ]:
        row = dict(source, **change)
        valid, held = reading.constrain([row])
        graph = Graph()
        reason = held[0][1] if held else ""
        if valid and not (row["value"] in row["quote"] and row["value"] == pid["final"]):
            reason = "候选日期与签署结论不符"
        if not reason and not approved:
            reason = "等候审核"
        if not reason:
            graph.add((ex[pid["id"]], ex.finalReport, ex[row["doc"]]))
            graph.add((ex[row["doc"]], ex.date, Literal(row["value"])))
        values = graph.query("SELECT ?report ?date WHERE { ?p b:finalReport ?report . ?report b:date ?date }",
                             initBindings={"p": ex[pid["id"]]}, initNs={"b": ex})
        start, end = row["start"], row["end"]
        result[label] = {"页": row["page"], "区间": f"[{start}, {end})", "声明引文": row["quote"],
                         "实际截取": text[start:end], "候选值": row["value"],
                         "审核": reason or "通过", "服务返回": [[str(r).split("/")[-1], str(d)] for r,d in values]}
    return result


def compare():
    """Fixed candidates, no model call. Check the third line of the education bid."""
    facts = score.projects()
    correct = score.read_draft("Z1-V1")
    reports = {}
    for name in ("V2", "V3", "遮页"):
        draft = score.read_draft("Z1-" + name) if name != "遮页" else deepcopy(correct)
        if name == "遮页":
            draft.pages["21"] = None
        line = draft.rows[2]
        code = next(k for k,p in facts.items() if p["title"] == line[1])
        title_hit = facts[code]["report"]
        actual = draft.pages[line[3]]
        reports[name] = {"按项目名查档案": title_hit, "按本稿页码取证": actual.split("，")[0] if actual else "不可读",
                         "核项目与范围": score.audit(draft)["rows"][2]["status"]}
    return reports


def pump():
    from rdflib import Graph, Namespace, RDF, SH
    from pyshacl import validate
    b = Namespace("https://example.org/bid/")
    required = {b["P-101"]}
    prefix = "@prefix b: <https://example.org/bid/> . @prefix sh: <http://www.w3.org/ns/shacl#> . "
    def check(data, target):
        triples = 'b:P-101 b:name "东区主泵" . ' + data
        graph = Graph().parse(data=prefix + triples, format="turtle")
        shape = "b:S a sh:NodeShape ; " + target + " ; sh:property [ sh:path b:flow ; sh:minCount 1 ] ."
        rules = Graph().parse(data=prefix + shape, format="turtle")
        passed, report, _ = validate(graph, shacl_graph=rules)
        # 此题没有子类和推理。独立枚举形状实际指定的目标，不能从违规数反推。
        focus = set(rules.objects(b.S, SH.targetNode))
        for cls in rules.objects(b.S, SH.targetClass):
            focus.update(graph.subjects(RDF.type, cls))
        failures = list(report.subjects(RDF.type, SH.ValidationResult))
        return {"应查数": len(required), "选中数": len(focus),
                "漏查": sorted(str(v).split("/")[-1] for v in required - focus),
                "违规数": len(failures), "形状通过": bool(passed),
                "复核意见": "清单有漏项" if required - focus else
                          ("缺少额定流量" if failures else "清单已核，流量有登记")}
    return {label: check(data, target) for label, data, target in [
        ("只按类型选，未登记类型", "", "sh:targetClass b:Pump"),
        ("清单点名，同一张空卡", "", "sh:targetNode b:P-101"),
        ("只补类型，按类型选", "b:P-101 a b:Pump .", "sh:targetClass b:Pump"),
        ("再填流量，按类型选", "b:P-101 a b:Pump ; b:flow 640 .", "sh:targetClass b:Pump"),
    ]}


def retrieval():
    relevant = set("ABCD")
    result = {}
    for returned in ["AABCEF", "ABCEF", "ABCDEF", ""]:
        unique = set(returned)
        hits = len(unique & relevant)
        result[returned or "空结果"] = {"不同证据数": len(unique), "漏掉": sorted(relevant - unique),
            "召回率": str(Fraction(hits, len(relevant))),
            "查准率": str(Fraction(hits, len(unique))) if unique else "分母为零"}
    return result


def experiment(key):
    if key == "two-scans":
        import claims
        return claims.replay()
    runners = {**enterprise.EXPERIMENTS, "invoice": invoices, "pump": pump, "trace": trace, "compare": compare,
               "retrieval": retrieval, "education": education}
    if key in runners:
        return runners[key]()
    if key == "delay":
        result = []
        for day, accepted in [(1, False), (-1, False), (-1, None)]:
            items = [("甲", -1, True, False), ("乙", day, accepted, False)]
            result.append({"确认延期": replay.overdue(items),
                           "待查": [name for name, _, ok, exempt in items
                                   if ok is None or exempt is None]})
        return result
    if key == "batch":
        results = {}
        for first in ("09:40", "10:05"):
            clocks = {41: first, 42: "09:50", 43: "10:00"}
            results["41 号发生在 " + first] = [
                {"收到": rows, "缺号": sorted(clocks.keys() - set(rows)),
                 "最新时刻": max(clocks[k] for k in rows)} for rows in ([41, 43], [41, 42, 43])]
        return results
    if key == "scope":
        return {note: {field: "±5%" if field == note else "待查" for field in ("额定流量", "扬程")}
                for note in ("脚注缺失", "额定流量", "扬程")}
    if key == "tool":
        shift = [(8*60, 11*60, "T-118"), (10*60+30, 16*60, "T-119")]
        return {"原记录（10、11、16 时）": replay.replay()["刀具"],
                "交接记录重叠（10:45）": replay.tool_at(shift, 10*60+45)}
    return replay.replay()[{"timeout": "查证", "pilot": "权重与得分"}[key]]
