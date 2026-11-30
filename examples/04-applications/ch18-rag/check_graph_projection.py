"""Show what a relation-only search projection loses from the RDF case.

The rows below are a teaching projection, not Microsoft GraphRAG Parquet input.
No external graph index, model, or query service is run.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from rdflib import Graph, Literal, Namespace, RDF
from rdflib.namespace import XSD


HERE = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[3]
ONTOLOGY = ROOT / "examples" / "shared" / "ontology"
QUERIES = ROOT / "examples" / "03-formalization" / "ch13-sparql" / "queries"
OB = Namespace("https://example.org/ontology-book/")
REVISION = OB["PROC-07@r2"]


def clone(graph: Graph) -> Graph:
    result = Graph()
    for triple in graph:
        result.add(triple)
    return result


def one_literal(graph: Graph, subject, predicate) -> str:
    values = list(graph.objects(subject, predicate))
    if len(values) != 1:
        raise ValueError(f"Expected one value for {subject} / {predicate}, got {values}")
    return str(values[0])


def optional_literal(graph: Graph, subject, predicate) -> str | None:
    values = list(graph.objects(subject, predicate))
    if len(values) > 1:
        raise ValueError(f"Expected at most one value for {subject} / {predicate}, got {values}")
    return str(values[0]) if values else None


def edge_rows(graph: Graph) -> list[dict[str, str]]:
    """Retain only identity and the directed applicability relation."""
    rows = []
    for revision, asset in graph.subject_objects(OB.appliesToAsset):
        if (revision, RDF.type, OB.ProcedureRevision) not in graph:
            continue
        rows.append({
            "source": one_literal(graph, revision, OB.recordId),
            "predicate": "appliesToAsset",
            "target": one_literal(graph, asset, OB.recordId),
        })
    return sorted(rows, key=lambda item: (item["source"], item["target"]))


def business_fields(graph: Graph) -> list[dict[str, str | None]]:
    rows = []
    for revision, asset in graph.subject_objects(OB.appliesToAsset):
        if asset != OB["EQ-17"] or (revision, RDF.type, OB.ProcedureRevision) not in graph:
            continue
        rows.append({
            "revision": one_literal(graph, revision, OB.recordId),
            "status": one_literal(graph, revision, OB.status),
            "effective_from": optional_literal(graph, revision, OB.effectiveFrom),
            "effective_until": optional_literal(graph, revision, OB.effectiveUntil),
        })
    return sorted(rows, key=lambda item: item["revision"])


def cq02(graph: Graph) -> list[str]:
    query = (QUERIES / "cq02.rq").read_text(encoding="utf-8")
    return [str(row.id) for row in graph.query(query)]


def evaluate() -> dict:
    baseline = Graph().parse(ONTOLOGY / "data.ttl", format="turtle")
    baseline_edges = edge_rows(baseline)
    baseline_answer = cq02(baseline)

    later_start = clone(baseline)
    old_start = Literal("2026-03-01", datatype=XSD.date)
    if (REVISION, OB.effectiveFrom, old_start) not in later_start:
        raise ValueError("The fixed r2 effective-from date changed")
    later_start.remove((REVISION, OB.effectiveFrom, old_start))
    later_start.add((REVISION, OB.effectiveFrom, Literal("2026-04-01", datatype=XSD.date)))

    draft = clone(baseline)
    if (REVISION, OB.status, Literal("approved")) not in draft:
        raise ValueError("The fixed r2 approval status changed")
    draft.remove((REVISION, OB.status, Literal("approved")))
    draft.add((REVISION, OB.status, Literal("draft")))
    draft.remove((REVISION, RDF.type, OB.ApprovedRevision))
    draft.remove((REVISION, OB.approvedAt, None))

    later_edges = edge_rows(later_start)
    draft_edges = edge_rows(draft)
    result = {
        "synthetic": True,
        "scope": "RDF data.ttl plus two separate in-memory counterfactuals; not a GraphRAG import",
        "query_date": "2026-03-05",
        "teaching_edge_projection": baseline_edges,
        "baseline": {
            "business_fields": business_fields(baseline),
            "cq02_answer": baseline_answer,
        },
        "postpone_r2_start": {
            "changed_field": "PROC-07@r2 effectiveFrom: 2026-03-01 -> 2026-04-01",
            "same_edge_projection": later_edges == baseline_edges,
            "business_fields": business_fields(later_start),
            "cq02_answer": cq02(later_start),
        },
        "make_r2_draft": {
            "changed_field": "PROC-07@r2 status: approved -> draft; remove ApprovedRevision type and approvedAt",
            "same_edge_projection": draft_edges == baseline_edges,
            "business_fields": business_fields(draft),
            "cq02_answer": cq02(draft),
        },
        "projection_omits": ["status", "effectiveFrom", "effectiveUntil"],
        "real_graph_index_or_model_run": False,
    }
    if (
        [row["source"] for row in baseline_edges if row["target"] == "EQ-17"]
        != ["PROC-07@r1", "PROC-07@r2", "PROC-07@r3"]
        or baseline_answer != ["PROC-07@r2"]
        or not result["postpone_r2_start"]["same_edge_projection"]
        or result["postpone_r2_start"]["cq02_answer"] != []
        or not result["make_r2_draft"]["same_edge_projection"]
        or result["make_r2_draft"]["cq02_answer"] != []
    ):
        raise ValueError("The fixed projection-loss example changed")
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare with saved report")
    args = parser.parse_args()
    result = evaluate()
    if args.check:
        saved = json.loads((HERE / "graph-projection-results.json").read_text(encoding="utf-8"))
        if result != saved:
            raise SystemExit("Graph projection result differs from saved report")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
