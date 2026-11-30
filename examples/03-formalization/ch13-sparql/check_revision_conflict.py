"""Show that valid individual records can still yield an ambiguous answer."""

from __future__ import annotations

import argparse
import copy
import json
import sys
from datetime import date
from itertools import combinations
from pathlib import Path

from pyshacl import validate
from rdflib import Graph

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "examples" / "03-formalization" / "ch11-rdf"))
from build_graph import build_graph  # noqa: E402


HERE = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[3]
RECORDS = ROOT / "examples" / "shared" / "case" / "records.json"
OVERLAP_REVISION = ROOT / "examples" / "shared" / "case" / "overlap-revision.json"
QUERY = HERE / "queries" / "cq02.rq"
OVERLAP_QUERY = HERE / "queries" / "overlapping-approved-revisions.rq"
SHAPES = ROOT / "examples" / "shared" / "ontology" / "shapes.ttl"
SAVED = HERE / "revision-conflict-results.json"


def candidates(graph: Graph, query: str) -> list[str]:
    return [str(row.id) for row in graph.query(query)]


def overlap_pairs(graph: Graph) -> list[dict[str, str]]:
    query = OVERLAP_QUERY.read_text(encoding="utf-8")
    return [
        {
            "document_id": str(row.documentId),
            "asset_id": str(row.assetId),
            "first_id": str(row.firstId),
            "second_id": str(row.secondId),
        }
        for row in graph.query(query)
    ]


def expected_overlap_pairs(records: dict) -> list[dict[str, str]]:
    """Independently check the teaching interval rule on the source JSON."""
    approved = [item for item in records["document_revisions"] if item["status"] == "approved"]
    intervals = {}
    for item in approved:
        if item["id"] in intervals:
            raise ValueError(f"Duplicate approved revision ID: {item['id']}")
        start = date.fromisoformat(item["effective_from"])
        end = date.fromisoformat(item["effective_until"]) if item["effective_until"] else None
        if end is not None and end <= start:
            raise ValueError(f"Invalid half-open interval for {item['id']}")
        intervals[item["id"]] = (start, end)
    result = []
    for first, second in combinations(sorted(approved, key=lambda item: item["id"]), 2):
        if (first["document_id"], first["applies_to_asset_id"]) != (
            second["document_id"], second["applies_to_asset_id"]
        ):
            continue
        first_start, first_end = intervals[first["id"]]
        second_start, second_end = intervals[second["id"]]
        if (first_end is None or second_start < first_end) and (
            second_end is None or first_start < second_end
        ):
            result.append({
                "document_id": first["document_id"],
                "asset_id": first["applies_to_asset_id"],
                "first_id": first["id"],
                "second_id": second["id"],
            })
    result.sort(key=lambda item: (
        item["document_id"], item["asset_id"], item["first_id"], item["second_id"]
    ))
    return result


def checked_overlap_pairs(records: dict, graph: Graph) -> list[dict[str, str]]:
    queried = overlap_pairs(graph)
    if queried != expected_overlap_pairs(records):
        raise ValueError("SPARQL overlap pairs differ from the independent JSON date check")
    return queried


def conforms(graph: Graph, shapes: Graph) -> bool:
    valid, _report_graph, _report_text = validate(
        data_graph=graph,
        shacl_graph=shapes,
        inference="none",
    )
    return bool(valid)


def decision(ids: list[str]) -> dict:
    if not ids:
        return {"status": "no_recorded_candidate", "selected": None}
    if len(ids) > 1:
        return {"status": "conflict_requires_review", "selected": None}
    return {"status": "one_candidate", "selected": ids[0]}


def report() -> dict:
    records = json.loads(RECORDS.read_text(encoding="utf-8"))
    if records.get("synthetic") is not True:
        raise ValueError("This counterfactual requires the book's synthetic records")
    changed = copy.deepcopy(records)
    added = json.loads(OVERLAP_REVISION.read_text(encoding="utf-8"))
    changed["document_revisions"].append(added)

    different_document = copy.deepcopy(records)
    different_document["document_revisions"].append({
        **added,
        "id": "PROC-08@r1",
        "document_id": "PROC-08",
        "title": "另一份设备检查规程",
    })
    different_asset = copy.deepcopy(records)
    different_asset["document_revisions"].append({
        **added,
        "id": "PROC-07@r5",
        "applies_to_asset_id": "EQ-18",
    })
    draft_overlap = copy.deepcopy(records)
    draft_overlap["document_revisions"].append({
        **added,
        "status": "draft",
        "approved_at": None,
    })

    query = QUERY.read_text(encoding="utf-8")
    shapes = Graph().parse(SHAPES, format="turtle")
    baseline = build_graph(records)
    counterfactual = build_graph(changed)
    other_document_graph = build_graph(different_document)
    other_asset_graph = build_graph(different_asset)
    draft_graph = build_graph(draft_overlap)
    baseline_ids = candidates(baseline, query)
    changed_ids = candidates(counterfactual, query)
    return {
        "synthetic": True,
        "query_date": "2026-03-05",
        "baseline": {
            "candidates": baseline_ids,
            "shacl_conforms": conforms(baseline, shapes),
            "interval_overlap_pairs": checked_overlap_pairs(records, baseline),
            "answer_policy": decision(baseline_ids),
        },
        "overlap_counterfactual": {
            "added_revision": added,
            "candidates": changed_ids,
            "shacl_conforms": conforms(counterfactual, shapes),
            "interval_overlap_pairs": checked_overlap_pairs(changed, counterfactual),
            "answer_policy": decision(changed_ids),
        },
        "scope_controls": {
            "different_document_overlap_pairs": checked_overlap_pairs(
                different_document, other_document_graph
            ),
            "different_asset_overlap_pairs": checked_overlap_pairs(
                different_asset, other_asset_graph
            ),
            "draft_overlap_pairs": checked_overlap_pairs(draft_overlap, draft_graph),
        },
        "interval_policy": "same document and asset; approved only; [effective_from, effective_until); missing end means open in this teaching case",
        "boundary": "The added revision comes from an author-written fixture and enters only the in-memory graph; it has no independently reviewed source.",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare with the reviewed saved result")
    parser.add_argument("--write", action="store_true", help="update the saved result after review")
    args = parser.parse_args()
    if args.check and args.write:
        parser.error("--check and --write are mutually exclusive")
    result = report()
    if args.check:
        saved = json.loads(SAVED.read_text(encoding="utf-8"))
        if result != saved:
            raise SystemExit("Revision conflict result differs from the saved result")
    output = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.write:
        temporary = SAVED.with_suffix(".json.tmp")
        temporary.write_text(output, encoding="utf-8")
        temporary.replace(SAVED)
    print(output, end="")


if __name__ == "__main__":
    main()
