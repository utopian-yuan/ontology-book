"""Reproduce the chapter 2 comparisons with isolated, synthetic inputs."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from owlrl import DeductiveClosure, RDFS_Semantics
from pyshacl import validate
from rdflib import Graph, Literal, Namespace
from rdflib.namespace import DCTERMS, RDF, RDFS, SH


HERE = Path(__file__).resolve().parent
LIB = Namespace("https://example.org/learning/")
WORK = Namespace("https://example.org/work/")
QUERY = (HERE / "resources.rq").read_text(encoding="utf-8")
SUBCLASS = (LIB.Textbook, RDFS.subClassOf, LIB.LearningResource)
NOTE_TYPE = (LIB.notes, RDF.type, LIB.Textbook)
TITLE = (LIB.notes, DCTERMS.title, Literal("统计学讲义", lang="zh"))


def read(filename):
    return Graph().parse(HERE / filename, format="turtle")


def expanded(data):
    # Never feed a previous run's conclusions back into the original input.
    graph = Graph()
    graph += data
    DeductiveClosure(RDFS_Semantics).expand(graph)
    return graph


def resources(graph):
    return sorted(str(row.item).removeprefix(str(LIB)) for row in graph.query(QUERY))


def chapter_one():
    """Apply exactly the same query to the two works in table 1-4, separately."""
    data = Graph()
    data.add(SUBCLASS)
    data.add((LIB["观星入门"], RDF.type, LIB.Textbook))
    data.add((LIB["月相观察"], RDF.type, LIB.LearningResource))
    return {"direct": resources(data), "rdfs": resources(expanded(data))}


def search_with_title(data):
    """Keep classification fixed and vary just the title requirement."""
    data.remove(TITLE)
    graph = expanded(data)
    query = """PREFIX ex: <https://example.org/learning/>
PREFIX dct: <http://purl.org/dc/terms/>
SELECT ?item ?title WHERE {
    ?item a ex:LearningResource .
    %s
}"""
    clause = "?item dct:title ?title ."
    return {
        mode: [{"item": str(row.item).removeprefix(str(LIB)), "title": row.title} for row in graph.query(query % term)]
        for mode, term in (("required", clause), ("optional", "OPTIONAL { " + clause + " }"))
    }


def violations(data, shape, focus, path):
    if (None, SH.targetNode, focus) not in shape:
        raise ValueError("The focus node must be selected independently of its values")
    conforms, report, _ = validate(data, shacl_graph=shape, inference="none")
    counts = {"min": 0, "max": 0, "class": 0}
    keys = {SH.MinCountConstraintComponent: "min", SH.MaxCountConstraintComponent: "max",
            SH.ClassConstraintComponent: "class"}
    for result in report.subjects(RDF.type, SH.ValidationResult):
        if report.value(result, SH.focusNode) != focus or report.value(result, SH.resultPath) != path:
            raise ValueError("Unexpected focus or path in report")
        counts[keys[report.value(result, SH.sourceConstraintComponent)]] += 1
    if conforms != (sum(counts.values()) == 0):
        raise ValueError("Inconsistent validation report")
    return counts


def library():
    variants = {
        "original": (None, None),
        "no_title": (TITLE, None),
        "typo": (TITLE, (LIB.notes, DCTERMS.title, Literal("统记学讲义", lang="zh"))),
        "bilingual": (None, (LIB.notes, DCTERMS.title, Literal("Statistics Notes", lang="en"))),
        "no_subclass": (SUBCLASS, None),
        "explicit_resource": (SUBCLASS, (LIB.notes, RDF.type, LIB.LearningResource)),
    }
    shape = read("title-shape.ttl")
    result = {"chapter_one": chapter_one()}
    for key, (drop, add) in variants.items():
        data = read("notes.ttl")
        if set(data) != {SUBCLASS, NOTE_TYPE, TITLE}:
            raise ValueError("Expected exactly the three statements in figure 2-1")
        if drop:
            data.remove(drop)
        if add:
            data.add(add)
        report = violations(data, shape, LIB.notes, DCTERMS.title)
        result[key] = {
            "direct": resources(data),
            "rdfs": resources(expanded(data)),
            "titles": len(set(data.objects(LIB.notes, DCTERMS.title))),
            "title_violations": report["min"],
        }
    result["search_with_title"] = search_with_title(read("notes.ttl"))
    return result


def orders():
    order, part = WORK["WO-BAD-TYPE"], WORK["CMP-17"]
    shape = read("order-shape.ttl")
    result = {}
    for key in ("direct", "rdfs", "subclass_only", "no_target"):
        data = read("order.ttl")
        if key == "rdfs":
            data = expanded(data)
        elif key == "subclass_only":
            data.add((WORK.Component, RDFS.subClassOf, WORK.Equipment))
        elif key == "no_target":
            data.remove((order, WORK.hasTarget, part))
        result[key] = {
            "targets": len(set(data.objects(order, WORK.hasTarget))),
            "equipment_type_in_graph": (part, RDF.type, WORK.Equipment) in data,
            "violations": violations(data, shape, order, WORK.hasTarget),
        }
    return result


def sharing():
    # The catalogue codes and the two model versions belong to this example only.
    records = {"甲": "T", "乙": "G", "丙": "Y"}
    mapping = {"T": LIB.Textbook, "G": LIB.LabGuide, "Y": LIB.Yearbook}
    result = {}
    for version in ("old", "new", "missing_mapping"):
        data = Graph()
        data.add(SUBCLASS)
        if version != "old":
            data.add((LIB.LabGuide, RDFS.subClassOf, LIB.LearningResource))
        for name, code in records.items():
            data.add((LIB.library, LIB.holds, LIB[name]))
            if version == "missing_mapping" and code == "G":
                continue
            data.add((LIB[name], RDF.type, mapping[code]))
        members = resources(expanded(data))
        result[version] = {
            "teaching": [name for name in records if name in members],
            "holdings": [name for name in records if (LIB.library, LIB.holds, LIB[name]) in data],
        }
    expected, received = set(result["new"]["teaching"]), {"乙", "丙"}
    result["same_count"] = {"missing": sorted(expected - received), "extra": sorted(received - expected)}
    return result


def hours():
    result = {}
    for review in (1, 2):
        shared = 2 + 3 * review
        result[f"review_{review}h"] = {
            "first_saving": 42 // (12 - shared) + 1,
            "rows": [
                {"changes": n, "separate": 12 * n, "shared": 42 + shared * n,
                 "saved": (12 - shared) * n - 42}
                for n in range(12)
            ],
        }
    return result


EXPERIMENTS = {"library": library, "orders": orders, "sharing": sharing, "hours": hours}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", nargs="?", choices=[*EXPERIMENTS, "all"], default="all")
    parser.add_argument("--check", action="store_true", help="compare with the saved results")
    args = parser.parse_args()
    result = {key: run() for key, run in EXPERIMENTS.items() if args.part in (key, "all")}
    if args.check:
        expected = json.loads((HERE / "results.json").read_text(encoding="utf-8"))
        if args.part != "all":
            expected = {args.part: expected[args.part]}
        if result != expected:
            raise SystemExit(f"Unexpected results for {args.part}: {result}")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
