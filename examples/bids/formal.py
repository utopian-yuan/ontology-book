"""第 12—17 章。对照图、查询、形状及有意注入的反例。"""
import json
from copy import deepcopy
from rdflib import Graph, Dataset, Literal, RDF, RDFS, OWL
from rdflib.compare import isomorphic
from owlrl import DeductiveClosure, OWLRL_Semantics
from pyshacl import validate

from ledger import BASE, B, build
from issue import raw, record
from score import read_draft, audit, candidates, projects, education


def load(name):
    return Graph().parse(BASE / (name + ".ttl"), format="turtle")


def first():
    g = load("first")
    assert len(g) == 7 and (B["YS-A"], B.basedOn, B["HT-A"]) in g
    assert "依据合同 HT-A" in record("YS-A")[2]["第 1 页　验收对象"]
    assert str(g.value(B["final-A"], B.passedOn)) in record("YS-A")[2]["第 2 页　验收结论"]
    for fmt in ("turtle", "nt", "json-ld"):
        returned = Graph().parse(data=g.serialize(format=fmt), format=fmt)
        assert isomorphic(g, returned)
        print(fmt, len(g), len(returned), "往返同构")
    ds = Dataset()
    for copy in (B.scan1, B.scan2):
        page = ds.graph(copy)
        for triple in g:
            page.add(triple)
        ds.default_graph.add((copy, B.fromPage, B["YS-A-p1"]))
        ds.default_graph.add((copy, B.fromPage, B["YS-A-p2"]))
    union = ds.graph(B.scan1) + ds.graph(B.scan2)
    assert len(union) == 7 and len(ds.default_graph) == 4
    assert set(union.objects(B["YS-A"], B.records)) == {B["final-A"]}
    print("两份教学复扫，各 7 条。事实并集", len(union), "来源登记", len(ds.default_graph), "终验 1 次")
    alt = deepcopy(g)
    alt.set((B["YS-A"], B.basedOn, Literal("HT-A")))
    assert len(alt) == len(g) and not isomorphic(g, alt)
    trace = lambda graph: list(graph.objects(B["YS-A"], B.basedOn / B.project))
    assert trace(g) == [B["PRJ-2024-001"]] and not trace(alt)
    print("把合同标识抄成文字，条数仍为 7，通向立项的路径消失。")


def close(g):
    copy = Graph()
    for t in g:
        copy.add(t)
    DeductiveClosure(OWLRL_Semantics).expand(copy)
    return copy


def inference():
    g = load("model")
    test = (B["PRJ-2024-032"], RDF.type, B.GovernanceProject)
    e = (B["PRJ-2025-036"], RDF.type, B.GovernanceProject)
    sub = (B.deliversModule, RDFS.subPropertyOf, B.builds)
    for name, model, expected in [
        ("显式", g, (False, False)), ("展开", close(g), (True, True)),
        ("撤去子属性并从显式图重算", close(g - Graph().add(sub)), (False, True))]:
        actual = test in model, e in model
        print(name, "B、E 是否命中治理建设类", *actual)
        assert actual == expected and not list(model.triples((None, B.score, None)))
    # 没有一条规则把分类自动当成计分。
    assert sub in g


def query(g, i, replace=()):
    source = (BASE / f"q{i}.rq").read_text(encoding="utf-8")
    if replace:
        assert source.count(replace[0]) == 1
        source = source.replace(*replace)
    return [[None if x is None else str(x).removeprefix(str(B)) for x in line] for line in g.query(source)]


def queries():
    g = load("z1")
    assert isomorphic(build(), g)
    rows = {}
    for i in range(1, 10):
        records = query(g, i)
        rows[str(i)] = records
        print("q" + str(i), len(records), "行")
        if i in (4, 5, 9):
            for r in records:
                print(" ", *r)
    frozen = json.loads((BASE / "expected.json").read_text(encoding="utf-8"))
    for key, values in rows.items():
        assert values == frozen[key], ("逐行差异", key, values)
    assert [r[0] for r in rows["4"] if r[1] == "候选"] == list("ABE")
    assert rows["5"][-1][1:] == ["E", "E", "B", "20", "21", "SM-B2"]
    assert [r[:2] for r in rows["9"]] == [[k, "YS-" + n] for k,n in ("AA","BB","BG","DC","EE")]
    assert [r[0] for r in rows["3"] if r[1] is None] == ["D"]
    assert not query(g, 7, ("b:Z1 ", "b:Z2 "))
    assert not query(g, 7, ('b:YS-E "1"', 'b:YS-E "2"'))
    assert not query(g, 7, ('"编制与内部审查"', '"对外递交"'))


def focus(g, expected, typed, *, infer="none"):
    shape = load("line-shape")
    if not typed:
        from rdflib.namespace import SH
        shape.remove((B.CheckLine, SH.targetClass, None))
        shape.add((B.CheckLine, SH.targetObjectsOf, B.line))
    if infer == "rdfs":
        # 校验器通常在自己的副本上推理。先展开在同一张工作图上，才可独立盘点目标。
        from owlrl import RDFS_Semantics
        g = deepcopy(g)
        DeductiveClosure(RDFS_Semantics).expand(g)
    ok, results, _ = validate(g, shacl_graph=shape, inference="none")
    from rdflib.namespace import SH
    matches = set(g.subjects(RDF.type, B.Claim)) if typed else set(g.objects(None, B.line))
    failures = set(results.objects(None, SH.focusNode))
    violations = list(results.subjects(RDF.type, SH.ValidationResult))
    return len(expected), len(matches), len(expected - matches), len(failures), len(violations), bool(ok)


def validation():
    g = load("z1")
    # 以 V2 业绩表三行建立外部应查集合，移去另两稿及其行的类型。
    for other in [B["Z1-V1"], B["Z1-V3"]]:
        for r in list(g.objects(other, B.line)):
            g.remove((r, None, None))
        g.remove((other, B.line, None))
    expected = {B[f"Z1-V2-L{row[0]}"] for row in read_draft("Z1-V2").rows}
    assert expected == set(g.objects(B["Z1-V2"], B.line))
    removed = deepcopy(g)
    removed.remove((None, RDF.type, B.Claim))
    derived = deepcopy(removed)
    derived.add((B.line, RDFS.range, B.Claim))
    corrected = deepcopy(g)
    corrected.set((B["Z1-V2-p21"], B.proves, B["PRJ-2025-036"]))
    checks = [
        ("按类，显式", g, True, "none", (3,3,0,1,2,False)),
        ("删类型", removed, True, "none", (3,0,3,0,0,True)),
        ("按包含关系", removed, False, "none", (3,3,0,1,2,False)),
        ("加值域，不展开", derived, True, "none", (3,0,3,0,0,True)),
        ("加值域，展开", derived, True, "rdfs", (3,3,0,1,2,False)),
        ("只改证明对象的纸面分支", corrected, True, "none", (3,3,0,0,0,True)),
    ]
    print("应查 实查 漏查 出错节点 报告条数 形状是否通过")
    for name, data, typed, inference, wanted in checks:
        got = focus(data, expected, typed, infer=inference)
        print(name, *got)
        assert got == wanted, (got, wanted)


def rules():
    education()
    original = read_draft("Z1-V1")
    dup = deepcopy(original)
    dup.rows.append(("4", *dup.rows[1][1:]))
    assert audit(dup)["rows"][-1]["status"] == "重复" and audit(dup)["total"] == 6
    masked = deepcopy(original)
    masked.pages["21"] = None
    wrong = read_draft("Z1-V2")
    assert audit(masked)["if_readable"] == 6 and audit(wrong)["if_readable"] == 4
    missing = deepcopy(original)
    del missing.pages["21"]
    assert audit(missing)["rows"][2]["status"] == "退回"
    dup.pages["31"] = read_draft("Z1-V2").pages["21"]
    dup.rows[-1] = ("4", *dup.rows[-1][1:3], "31", None)
    assert audit(dup)["rows"][3]["status"] == "重复"
    for draft in [wrong, missing, masked, dup]:
        result = audit(draft)
        row = result["rows"][-1]
        print(result["draft"], result["rule"], row["refs"], row["status"], row["reason"],
              result["total"], result["if_readable"])
    print("另加同一项目一行，贡献为 0。缺可读页与已核错页的确认值相同，可补证的范围不同。")


def tests():
    reference = set("ABE")
    for how in ["id", "buyer"]:
        records = candidates("Z1", link=how)
        returned = set(records)
        print(how, sorted(returned), "多收", sorted(returned-reference), "漏收", sorted(reference-returned),
              "封顶", min(2*len(returned), 6))
        assert returned == (reference if how == "id" else set("ABDE"))
    changed = projects()
    for day, wanted in [("2023-09-30", False), ("2023-10-01", True),
                        ("2026-09-30", True), ("2026-10-01", False)]:
        changed["A"]["final"] = day
        assert ("A" in candidates("Z1", data=changed)) == wanted
    altered = read_draft("Z1-V1")
    altered.pages["10"], altered.pages["15"] = altered.pages["15"], altered.pages["10"]
    assert audit(altered)["projects"] == ["E"]
    print("四个日期端点对照、另一份错配副本通过。")


def run(n):
    [first, inference, queries, validation, rules, tests][n - 12]()
