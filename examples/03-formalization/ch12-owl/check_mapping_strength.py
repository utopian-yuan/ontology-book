"""Compare no mapping, one-way subclassing, and class equivalence.

This independent synthetic graph does not load the published PROV-O ontology
or modify the book's main ontology and instance data.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from owlrl import DeductiveClosure, OWLRL_Semantics
from rdflib import Graph, Namespace, OWL, RDF, RDFS


HERE = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[3]
SAVED = HERE / "mapping-strength-results.json"
OB = Namespace("https://example.org/ontology-book/")
PROV = Namespace("http://www.w3.org/ns/prov#")
MAINTENANCE = OB["MAP-MAINT-1"]
REVIEW = OB["MAP-REVIEW-1"]


def base_graph() -> Graph:
    graph = Graph()
    graph.bind("ob", OB)
    graph.bind("prov", PROV)
    graph.add((OB.MaintenanceEvent, RDF.type, OWL.Class))
    graph.add((PROV.Activity, RDF.type, OWL.Class))
    graph.add((MAINTENANCE, RDF.type, OB.MaintenanceEvent))
    graph.add((REVIEW, RDF.type, PROV.Activity))
    return graph


def classifications(graph: Graph) -> dict[str, bool]:
    return {
        "maintenance_is_prov_activity": (
            MAINTENANCE, RDF.type, PROV.Activity
        ) in graph,
        "review_is_maintenance_event": (
            REVIEW, RDF.type, OB.MaintenanceEvent
        ) in graph,
    }


def scenario(mapping: str) -> dict:
    graph = base_graph()
    if mapping == "subclass":
        graph.add((OB.MaintenanceEvent, RDFS.subClassOf, PROV.Activity))
    elif mapping == "equivalent":
        graph.add((OB.MaintenanceEvent, OWL.equivalentClass, PROV.Activity))
    elif mapping != "none":
        raise ValueError(f"Unknown mapping: {mapping}")

    before = classifications(graph)
    DeductiveClosure(OWLRL_Semantics).expand(graph)
    return {
        "mapping_axiom": mapping,
        "before_owlrl": before,
        "after_owlrl": classifications(graph),
    }


def report() -> dict:
    return {
        "synthetic": True,
        "main_ontology_changed": False,
        "external_prov_ontology_loaded": False,
        "mapping_published": False,
        "author_intended_review_is_maintenance": False,
        "cases": {name: scenario(name) for name in ("none", "subclass", "equivalent")},
        "boundary": (
            "Only two synthetic individuals and one optional class axiom are used. "
            "The review activity is not a maintenance event by this example's "
            "author-defined meaning; no OWL disjointness or negative type is asserted. "
            "The result shows logical direction, not whether any mapping is "
            "semantically approved for a real domain."
        ),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare with saved result")
    parser.add_argument("--write", action="store_true", help="update the saved result after review")
    args = parser.parse_args()
    if args.check and args.write:
        parser.error("--check and --write are mutually exclusive")
    result = report()
    if args.check:
        saved = json.loads(SAVED.read_text(encoding="utf-8"))
        if saved != result:
            raise SystemExit("Mapping-strength result differs from the saved report")
    output = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.write:
        temporary = SAVED.with_suffix(".json.tmp")
        temporary.write_text(output, encoding="utf-8")
        temporary.replace(SAVED)
    print(output, end="")


if __name__ == "__main__":
    main()
