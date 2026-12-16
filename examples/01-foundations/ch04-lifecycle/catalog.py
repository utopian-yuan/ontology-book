"""Chapter 4. Combine explicit local Turtle inputs and run RDFS on a fresh copy."""

import argparse
import json
from pathlib import Path

from owlrl import DeductiveClosure, RDFS_Semantics
from rdflib import Graph, Namespace, RDF

HERE = Path(__file__).resolve().parent
EX = Namespace("https://example.org/ch04/")


def read(name):
    return Graph().parse(HERE / name, format="turtle")


def resources(asserted):
    # Derived types must not leak into the next trial when an axiom is removed.
    graph = Graph() + asserted
    DeductiveClosure(RDFS_Semantics).expand(graph)
    samples = {EX.guide: "指导书", EX.manual: "手册"}
    return [label for item, label in samples.items() if (item, RDF.type, EX.LearningResource) in graph]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    school = read("local.ttl")
    both = school + read("external.ttl")
    bridge = read("bridge.ttl")
    candidate = both + bridge
    result = {
        "只用校内分类": resources(school),
        "加入校外两条分类": resources(both),
        "再把全部技术资料列作学习资源": resources(candidate),
        "单独撤回新增的上位关系": resources(candidate - bridge),
    }
    if args.check:
        expected = json.loads((HERE / "expected.json").read_text(encoding="utf-8"))
        if expected["catalog"] != result:
            raise SystemExit(f"第 4 章分类结果与预期不同。实际结果为 {result}")
    print(json.dumps({"catalog": result}, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
