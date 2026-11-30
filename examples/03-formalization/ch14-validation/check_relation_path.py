"""Contrast a query path with an unjustified direct project relation.

The extra triple is added only to an in-memory copy of the teaching graph.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from owlrl import DeductiveClosure, OWLRL_Semantics
from rdflib import Graph, Namespace, RDF


HERE = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[3]
OB = Namespace("https://example.org/ontology-book/")
PATH_QUERY = """
PREFIX ob: <https://example.org/ontology-book/>
SELECT ?id WHERE {
  ?component a ob:Component ;
             ob:installedOn/ob:inProject ob:PRJ-01 ;
             ob:recordId ?id .
}
ORDER BY ?id
"""
DIRECT_QUERY = """
PREFIX ob: <https://example.org/ontology-book/>
SELECT ?id WHERE {
  ?component a ob:Component ;
             ob:inProject ob:PRJ-01 ;
             ob:recordId ?id .
}
ORDER BY ?id
"""


def load_graph() -> Graph:
    graph = Graph().parse(ROOT / "examples" / "shared" / "ontology" / "ontology.ttl", format="turtle")
    graph.parse(ROOT / "examples" / "shared" / "ontology" / "data.ttl", format="turtle")
    return graph


def copy_graph(source: Graph) -> Graph:
    graph = Graph()
    for triple in source:
        graph.add(triple)
    return graph


def ids(graph: Graph, query: str) -> list[str]:
    return [str(row.id) for row in graph.query(query)]


def evaluate() -> dict:
    source = load_graph()
    cq01 = (ROOT / "examples" / "03-formalization" / "ch13-sparql" / "queries" / "cq01.rq").read_text(encoding="utf-8")
    mistaken_relation = (OB["CMP-17"], OB.inProject, OB["PRJ-01"])
    component_equipment_type = (OB["CMP-17"], RDF.type, OB.Equipment)
    if mistaken_relation in source or component_equipment_type in source:
        raise ValueError("The teaching counterexample is already in the source graph")

    path_ids = ids(source, PATH_QUERY)
    direct_ids = ids(source, DIRECT_QUERY)
    baseline = copy_graph(source)
    DeductiveClosure(OWLRL_Semantics).expand(baseline)

    mistaken = copy_graph(source)
    mistaken.add(mistaken_relation)
    mistaken_cq01_before = ids(mistaken, cq01)
    DeductiveClosure(OWLRL_Semantics).expand(mistaken)

    return {
        "path_query_component_ids": path_ids,
        "direct_project_component_ids": direct_ids,
        "baseline_after_owlrl": {
            "CMP-17_is_Equipment": component_equipment_type in baseline,
            "CQ-01_device_ids": ids(baseline, cq01),
        },
        "mistaken_direct_assertion": {
            "triple": "CMP-17 inProject PRJ-01",
            "CQ-01_device_ids_before_owlrl": mistaken_cq01_before,
            "CMP-17_is_Equipment_after_owlrl": component_equipment_type in mistaken,
            "CQ-01_device_ids_after_owlrl": ids(mistaken, cq01),
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare with saved results")
    args = parser.parse_args()
    result = evaluate()
    if args.check:
        saved = json.loads((HERE / "relation-path-results.json").read_text(encoding="utf-8"))
        if result != saved:
            raise SystemExit("Relation-path contrast differs from saved report")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
