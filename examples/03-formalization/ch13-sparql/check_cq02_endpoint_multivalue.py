"""Contrast one and two CQ-02 end dates in isolated in-memory RDF graphs.

The published query and SHACL shapes are read, never modified. A temporary
maxCount shape demonstrates a possible input contract, not an approved rule.
"""

from __future__ import annotations

import argparse
import json
from datetime import date
from pathlib import Path

from pyshacl import validate
from rdflib import BNode, Graph, Literal, Namespace, RDF
from rdflib.namespace import XSD


HERE = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[3]
SAVED = HERE / "cq02-endpoint-multivalue-results.json"
OB = Namespace("https://example.org/ontology-book/")
SH = Namespace("http://www.w3.org/ns/shacl#")
REVISION = OB["PROC-07@r2"]
CASES = (
    ("published_snapshot", (), ["PROC-07@r2"]),
    ("one_expired_one_future", ("2026-03-04", "2026-03-10"), ["PROC-07@r2"]),
    ("two_future_dates", ("2026-03-10", "2026-03-20"), ["PROC-07@r2", "PROC-07@r2"]),
)


def validation(data: Graph, shapes: Graph) -> dict:
    conforms, report, _ = validate(
        data_graph=data,
        shacl_graph=shapes,
        inference="none",
        advanced=False,
        abort_on_first=False,
    )
    results = list(report.subjects(RDF.type, SH.ValidationResult))
    endpoint_max_count = [
        node for node in results
        if report.value(node, SH.sourceConstraintComponent) == SH.MaxCountConstraintComponent
        and report.value(node, SH.focusNode) == REVISION
        and report.value(node, SH.resultPath) == OB.effectiveUntil
    ]
    return {
        "conforms": bool(conforms),
        "violation_count": len(results),
        "r2_effectiveUntil_maxCount_violations": len(endpoint_max_count),
    }


def report() -> dict:
    source = json.loads((ROOT / "examples" / "shared" / "case" / "records.json").read_text(encoding="utf-8"))
    revision = next(item for item in source["document_revisions"] if item["id"] == "PROC-07@r2")
    if source.get("synthetic") is not True or revision["effective_until"] is not None:
        raise AssertionError("The source fixture must have one null r2 endpoint field")

    query = (HERE / "queries" / "cq02.rq").read_text(encoding="utf-8")
    marker = "SELECT ?id WHERE"
    if query.count(marker) != 1 or query.count('"2026-03-05"^^xsd:date') != 2:
        raise AssertionError("The fixed CQ-02 query no longer matches this comparison")
    distinct_query = query.replace(marker, "SELECT DISTINCT ?id WHERE", 1)
    published_shapes = Graph().parse(ROOT / "examples" / "shared" / "ontology" / "shapes.ttl", format="turtle")
    candidate_shapes = Graph()
    candidate_shapes += published_shapes
    property_shape = BNode()
    candidate_shapes.add((OB.ApprovedRevisionShape, SH.property, property_shape))
    candidate_shapes.add((property_shape, SH.path, OB.effectiveUntil))
    candidate_shapes.add((property_shape, SH.maxCount, Literal(1)))

    cases = []
    for name, end_dates, expected in CASES:
        graph = Graph().parse(ROOT / "examples" / "shared" / "ontology" / "data.ttl", format="turtle")
        if list(graph.objects(REVISION, OB.effectiveUntil)):
            raise AssertionError("The published r2 already has an endpoint")
        for value in end_dates:
            if date.fromisoformat(value) <= date.fromisoformat(revision["effective_from"]):
                raise AssertionError("Each temporary endpoint must be after the source start date")
            graph.add((REVISION, OB.effectiveUntil, Literal(value, datatype=XSD.date)))
        observed_end_dates = sorted(str(value) for value in graph.objects(REVISION, OB.effectiveUntil))
        raw = [str(row.id) for row in graph.query(query)]
        distinct = [str(row.id) for row in graph.query(distinct_query)]
        current_validation = validation(graph, published_shapes)
        candidate_validation = validation(graph, candidate_shapes)
        expected_candidate_violations = int(len(end_dates) > 1)
        if (
            observed_end_dates != list(end_dates)
            or raw != expected
            or distinct != ["PROC-07@r2"]
            or current_validation != {
                "conforms": True,
                "violation_count": 0,
                "r2_effectiveUntil_maxCount_violations": 0,
            }
            or candidate_validation != {
                "conforms": not bool(expected_candidate_violations),
                "violation_count": expected_candidate_violations,
                "r2_effectiveUntil_maxCount_violations": expected_candidate_violations,
            }
        ):
            raise AssertionError(f"Unexpected CQ-02 multi-endpoint result: {name}")
        cases.append({
            "case": name,
            "r2_effective_until_values": observed_end_dates,
            "raw_cq02_answers": raw,
            "distinct_cq02_answers": distinct,
            "published_shapes": current_validation,
            "temporary_max_count_shape": candidate_validation,
        })

    return {
        "synthetic": True,
        "query_asset": "EQ-17",
        "query_date": "2026-03-05",
        "source_r2_effective_from": revision["effective_from"],
        "source_r2_effective_until": revision["effective_until"],
        "main_files_changed": False,
        "candidate_policy_approved": False,
        "cases": cases,
        "boundary": "The two-date cases change only isolated RDF graphs, while source JSON has one scalar endpoint field. Each proposed end date is individually later than the source start date. DISTINCT hides repeated answer rows but cannot choose an authoritative date. The temporary sh:maxCount 1 rule checks value count in the selected graph only; it does not establish date order, interval uniqueness, provenance, or real approval.",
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
        raise SystemExit("CQ-02 multi-endpoint result differs from the saved result")
    output = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.write:
        temporary = SAVED.with_suffix(".json.tmp")
        temporary.write_text(output, encoding="utf-8")
        temporary.replace(SAVED)
    print(output, end="")


if __name__ == "__main__":
    main()
