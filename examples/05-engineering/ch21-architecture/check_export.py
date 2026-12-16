"""第 22 章。比较三份课堂安排的图和查询结果，再核对两笔盘点记录。"""
import argparse
import json
from pathlib import Path

from rdflib import Graph
from rdflib.compare import isomorphic

ROOMS = {
    "甲": 'c:s c:room [ c:name "东室" ; c:code "E" ] .',
    "乙": '_:room1 c:code "E" . c:s c:room _:room1 . _:room1 c:name "东室" .',
    "丙": 'c:s c:room [ c:name "东室" ], [ c:code "E" ] .',
}
TOGETHER = """
PREFIX c: <https://example.org/campus/>
ASK {
  c:s c:room ?room .
  ?room c:name "东室" ; c:code "E" .
}
"""
BINS = """@prefix ex: <https://example.org/> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .
ex:A-01 ex:source "P9" ; ex:checkedAt "2026-06-01T08:00:00Z"^^xsd:dateTime ;
        ex:quantity 0 .
ex:A-02 ex:source "P9" ; ex:checkedAt "2026-06-01T08:00:00Z"^^xsd:dateTime .
"""
STOCK = """
PREFIX ex: <https://example.org/>
SELECT ?bin ?q ?src ?checked WHERE {
  ?bin ex:source ?src ; ex:checkedAt ?checked .
  OPTIONAL { ?bin ex:quantity ?q }
} ORDER BY ?bin
"""


def calculate():
    graphs = {key: Graph().parse(data="@prefix c: <https://example.org/campus/> .\n" + data,
                                 format="turtle") for key, data in ROOMS.items()}
    result = {label: [len(g), isomorphic(graphs["甲"], g), bool(g.query(TOGETHER))]
              for label, g in graphs.items()}
    for name, extra in [("原盘点", ""), ("补零", "ex:A-02 ex:quantity 0 .")]:
        graph = Graph().parse(data=BINS + extra, format="turtle")
        result[name] = [[str(b).split("/")[-1], None if q is None else int(q),
                         str(src), t.toPython().isoformat()] for b, q, src, t in graph.query(STOCK)]
    return result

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
