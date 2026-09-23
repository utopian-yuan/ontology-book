"""Show that valid individual records can still yield an ambiguous answer."""

from __future__ import annotations

import argparse
import copy
import json
from pathlib import Path

from pyshacl import validate
from rdflib import Graph

from build_graph import build_graph


HERE = Path(__file__).resolve().parent
RECORDS = HERE.parent / "case" / "records.json"
QUERY = HERE / "queries" / "cq02.rq"
SHAPES = HERE / "shapes.ttl"
SAVED = HERE / "revision-conflict-results.json"


def candidates(graph: Graph, query: str) -> list[str]:
    return [str(row.id) for row in graph.query(query)]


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
    added = {
        "id": "PROC-07@r4",
        "document_id": "PROC-07",
        "title": "主泵 A 检修规程",
        "applies_to_asset_id": "EQ-17",
        "status": "approved",
        "approved_at": "2026-03-03",
        "effective_from": "2026-03-04",
        "effective_until": None,
    }
    changed["document_revisions"].append(added)

    query = QUERY.read_text(encoding="utf-8")
    shapes = Graph().parse(SHAPES, format="turtle")
    baseline = build_graph(records)
    counterfactual = build_graph(changed)
    baseline_ids = candidates(baseline, query)
    changed_ids = candidates(counterfactual, query)
    return {
        "synthetic": True,
        "query_date": "2026-03-05",
        "baseline": {
            "candidates": baseline_ids,
            "shacl_conforms": conforms(baseline, shapes),
            "answer_policy": decision(baseline_ids),
        },
        "overlap_counterfactual": {
            "added_revision": added,
            "candidates": changed_ids,
            "shacl_conforms": conforms(counterfactual, shapes),
            "answer_policy": decision(changed_ids),
        },
        "boundary": "The added record exists only in memory and has no independently reviewed source.",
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
