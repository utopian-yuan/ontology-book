"""Show how projecting a local record ID can hide the graph-node identity.

The second source node exists only in an in-memory copy. This experiment does
not decide whether the two IRIs refer to the same real-world equipment.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from rdflib import Graph, Literal, Namespace, RDF, URIRef


HERE = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[3]
SAVED = HERE / "record-id-projection-results.json"
OB = Namespace("https://example.org/ontology-book/")
SOURCE_B_NODE = URIRef("https://example.org/source-b/equipment/EQ-17")


def query_rows(graph: Graph, query: str) -> list[dict[str, str]]:
    return [
        {"node_iri": str(row.asset), "source_record_id": str(row.id)}
        for row in graph.query(query)
    ]


def report() -> dict:
    query = (ROOT / "examples" / "03-formalization" / "ch13-sparql" / "queries" / "cq01.rq").read_text(encoding="utf-8")
    select = "SELECT ?id WHERE"
    order = "ORDER BY ?id"
    if query.count(select) != 1 or query.count(order) != 1:
        raise AssertionError("The published CQ-01 query no longer matches this comparison")

    with_node = query.replace(select, "SELECT ?asset ?id WHERE", 1).replace(
        order, "ORDER BY ?id ?asset", 1
    )
    distinct_id = query.replace(select, "SELECT DISTINCT ?id WHERE", 1)

    baseline = Graph().parse(ROOT / "examples" / "shared" / "ontology" / "data.ttl", format="turtle")
    original = [str(row.id) for row in baseline.query(query)]
    if original != ["EQ-17", "EQ-18"] or (SOURCE_B_NODE, None, None) in baseline:
        raise AssertionError("The published CQ-01 baseline changed")

    candidate = Graph()
    candidate += baseline
    candidate.add((SOURCE_B_NODE, RDF.type, OB.Equipment))
    candidate.add((SOURCE_B_NODE, OB.inProject, OB["PRJ-01"]))
    candidate.add((SOURCE_B_NODE, OB.recordId, Literal("EQ-17")))

    projected = [str(row.id) for row in candidate.query(query)]
    distinct = [str(row.id) for row in candidate.query(distinct_id)]
    identified = query_rows(candidate, with_node)
    expected_identified = [
        {"node_iri": str(OB["EQ-17"]), "source_record_id": "EQ-17"},
        {"node_iri": str(SOURCE_B_NODE), "source_record_id": "EQ-17"},
        {"node_iri": str(OB["EQ-18"]), "source_record_id": "EQ-18"},
    ]
    if (
        len(candidate) != len(baseline) + 3
        or projected != ["EQ-17", "EQ-17", "EQ-18"]
        or distinct != ["EQ-17", "EQ-18"]
        or identified != expected_identified
    ):
        raise AssertionError("The local-ID projection counterexample changed")

    return {
        "synthetic": True,
        "entailment_used": False,
        "published_graph_triples": len(baseline),
        "in_memory_graph_triples": len(candidate),
        "published_cq01_ids": original,
        "added_node_iri": str(SOURCE_B_NODE),
        "added_node_local_record_id": "EQ-17",
        "cq01_ids_after_addition": projected,
        "distinct_ids_after_addition": distinct,
        "identity_preserving_rows": identified,
        "published_files_changed": False,
        "boundary": "Two RDF node IRIs share one source-record ID string in an isolated graph. DISTINCT removes a repeated projected row but does not reconcile the IRIs. Different IRIs alone do not prove that the nodes denote different real-world equipment; source scope and evidence must be reviewed before a sameAs or differentFrom decision.",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare with the saved teaching result")
    parser.add_argument("--write", action="store_true", help="save the reviewed teaching result")
    args = parser.parse_args()
    if args.check and args.write:
        parser.error("--check and --write are mutually exclusive")

    result = report()
    if args.check and result != json.loads(SAVED.read_text(encoding="utf-8")):
        raise SystemExit("Local-ID projection result differs from the saved result")
    output = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.write:
        temporary = SAVED.with_suffix(".json.tmp")
        temporary.write_text(output, encoding="utf-8")
        temporary.replace(SAVED)
    print(output, end="")


if __name__ == "__main__":
    main()
