"""把已由作者核读的教育标练习登记转为图。仅限本批摘录。"""
import re
from rdflib import Graph, Namespace, Literal, RDF, XSD

from issue import HERE, record, raw
from score import projects, FIRM, read_draft

BASE = HERE / "graph"
B = Namespace("https://example.org/bid/")
SCOPE = {
    "A": "平台、数据标准、质量、主数据和资产目录",
    "B": "综合项目中的数据治理子系统",
    "C": "咨询成果，不含系统建设实施",
    "D": "建设系统，当前仍在试运行",
    "E": "五个系统中的主数据治理",
    "F": "数据治理平台，另一个主体",
    "G": "课程资源平台，不含治理子系统",
}


def date(day):
    return Literal(day, datatype=XSD.date)


def build():
    g = Graph()
    g.bind("b", B)
    facts = projects()

    def put(subject, **fields):
        for predicate, value in fields.items():
            g.add((subject, B[predicate], Literal(value) if type(value) is str else value))

    for k, p in facts.items():
        pr = B[p["id"]]
        contract = B[p["contract"]]
        put(pr, short=k, scope=SCOPE[k], category=p["kind"], title=p["title"])
        put(contract, project=pr, vendor=p["vendor"], buyer=p["buyer"],
            basis="合同登记和第 2 页第 2.1、2.2 条")
        if p["final"]:
            rep = B[p["report"]]
            ev = B["final-" + k]
            _, seen, body = record(p["report"])
            signed = re.search(r"双方签署日 (\S+?)，", body["第 2 页　签署栏"])[1]
            put(rep, basedOn=contract, records=ev, signedOn=date(signed), seen=date(seen))
            put(ev, forContract=contract, passedOn=date(p["final"]))
            if p["lead"]:
                put(rep, confirmed=p["lead"])
            g.add((ev, RDF.type, B.FinalAcceptance))
        if k in "ABCDE":
            doc = "RM-" + k
            fields = record(doc)[2]
            text = fields["任命事项"]
            start, name = re.search(r"自 (\S+) 起，任命(.+?)担任本项目负责人", text).groups()
            put(B["post-" + k], person=name, role="项目负责人", project=pr, since=date(start),
                until=fields["任职期限"], source=B[doc])
            if k == "E":
                assert "另指派林浩然为数据治理模块实施成员" in text
                put(B.postE2, person="林浩然", role="实施成员", project=pr, since=date(start),
                    until=fields["任职期限"], source=B[doc])
    # 工作稿的页位置按版本区分。实际证明对象取自卷内页，禁止抄回申报对象。
    for name in ("Z1-V1", "Z1-V2", "Z1-V3"):
        draft = read_draft(name)
        for row, title, a, b, _ in draft.rows:
            pid, = [p["id"] for p in facts.values() if title == p["title"]]
            line = B[name + "-L" + row]
            g.add((line, RDF.type, B.Claim))
            put(B[name], line=line)
            put(line, declared=B[pid], number=Literal(int(row)))
            for page, pred in [(a, "contractPage"), (b, "reportPage")]:
                f = B[name + "-p" + page]
                put(line, **{pred: f})
                body = draft.pages[page]
                actual = re.search(r"PRJ-\d{4}-\d{3}", body)[0]
                put(f, proves=B[actual], page=Literal(int(page)), source=B[body.partition("，")[0]])
    put(B["SM-B2"], copiedFrom=B["YS-B"])
    put(B["PRJ-2024-032"], deliversModule=B.campus4)
    g.add((B.campus4, RDF.type, B.GovernanceSystem))
    put(B["PRJ-2025-036"], builds=B.masterE)
    g.add((B.masterE, RDF.type, B.MasterSystem))
    put(B["ZT-D1"], about=B["HT-D"], finding=record("ZT-D1")[2]["签认"])
    approval = record("X1")[2]
    put(B.X1, company=FIRM, bid=B.Z1, purpose="编制与内部审查", user="周晓彤",
        version="1", seen=date(record("X1")[1]), end=Literal("2026-09-30T12:00:00+08:00", datatype=XSD.dateTime),
        limits=approval["限制"])
    for name in re.findall(r"[A-Z][A-Z0-9-]+", approval["批准的材料清单"]):
        put(B.X1, permits=B[name])
    # 为变更影响练习登记的依赖清单，不是另一次真实业务行动。
    for name, label in [("response", "三条业绩响应"), ("appendix", "合同与验收附件"),
                        ("review", "业绩复核任务"), ("person", "本标无人员联动分"),
                        ("same", "Q01 仍须单查")]:
        put(B[name], note=label)
        put(B.S01, **{("affects" if name in {"response","appendix","review"} else "unchanged"): B[name]})
    return g


if __name__ == "__main__":
    print(build().serialize(format="turtle"), end="")
