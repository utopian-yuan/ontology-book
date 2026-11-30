"""Contrast a recorded applicability link with an approved, effective revision.

Every variant adds one invented revision to an in-memory copy. The published
records, RDF data file, and five fixed expected answers stay unchanged.
"""

from __future__ import annotations

import argparse
import json
import sys
from copy import deepcopy
from datetime import date
from pathlib import Path

from rdflib import Graph, Literal, Namespace
from rdflib.namespace import XSD
from rdflib.plugins.sparql import prepareQuery

from answer_baseline import effective_procedures, explain_all


HERE = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[3]
ONTOLOGY = ROOT / "examples" / "shared" / "ontology"
CH11 = ROOT / "examples" / "03-formalization" / "ch11-rdf"
CH13 = ROOT / "examples" / "03-formalization" / "ch13-sparql"
SAVED = HERE / "cq04-scope-results.json"
OB = Namespace("https://example.org/ontology-book/")
ON_DATE = date(2026, 3, 5)
REVISION_ID = "PROC-18@r1"

sys.path.insert(0, str(CH11))
from build_graph import build_graph  # noqa: E402


def answers(records: dict, cq04_query, cq02_query) -> dict:
    graph: Graph = build_graph(records)
    json_cq04 = explain_all(records, "in-memory teaching input")["questions"]["CQ-04"]["answer"]
    rdf_cq04 = [str(row.id) for row in graph.query(cq04_query)]
    json_cq02 = effective_procedures(records, "EQ-18", ON_DATE)
    rdf_cq02 = [
        str(row.id)
        for row in graph.query(
            cq02_query,
            initBindings={
                "asset": OB["EQ-18"],
                "onDate": Literal(ON_DATE.isoformat(), datatype=XSD.date),
            },
        )
    ]
    if json_cq04 != rdf_cq04 or json_cq02 != rdf_cq02:
        raise AssertionError("JSON and RDF/SPARQL answers disagree")
    return {
        "cq04_recorded_target": {"json": json_cq04, "sparql": rdf_cq04},
        "cq02_approved_effective_EQ-18": {"json": json_cq02, "sparql": rdf_cq02},
    }


def evaluate() -> dict:
    source = json.loads((HERE / "records.json").read_text(encoding="utf-8"))
    cq04_query = prepareQuery((CH13 / "queries" / "cq04.rq").read_text(encoding="utf-8"))
    cq02_query = prepareQuery(
        (CH13 / "queries" / "cq02-parameterized.rq").read_text(encoding="utf-8")
    )
    expected = {
        "baseline": ([], []),
        "draft": ([REVISION_ID], []),
        "approved_future": ([REVISION_ID], []),
        "approved_current": ([REVISION_ID], [REVISION_ID]),
    }
    cases = []
    for name, status, effective_from in (
        ("baseline", None, None),
        ("draft", "draft", None),
        ("approved_future", "approved", "2026-03-10"),
        ("approved_current", "approved", "2026-03-01"),
    ):
        records = deepcopy(source)
        if name != "baseline":
            records["document_revisions"].append({
                "id": REVISION_ID,
                "document_id": "PROC-18",
                "title": "备用泵 B 检修规程",
                "applies_to_asset_id": "EQ-18",
                "status": status,
                "approved_at": "2026-02-27" if status == "approved" else None,
                "effective_from": effective_from,
                "effective_until": None,
            })
        result = answers(records, cq04_query, cq02_query)
        cq04_expected, cq02_expected = expected[name]
        if (
            result["cq04_recorded_target"]["json"] != cq04_expected
            or result["cq02_approved_effective_EQ-18"]["json"] != cq02_expected
        ):
            raise AssertionError(f"Unexpected result for {name}: {result!r}")
        cases.append({
            "case": name,
            "added_revision_status": status,
            "added_revision_effective_from": effective_from,
            "answers": result,
        })
    return {
        "synthetic": True,
        "query_date": ON_DATE.isoformat(),
        "cases": cases,
        "interpretation": "CQ-04 checks a recorded appliesToAsset target, regardless of approval or dates; CQ-02 additionally checks approval and the effective interval.",
        "boundary": "One invented revision per independent in-memory copy; no real document, approval, coverage proof, entailment, or published-case change.",
        "saved_inputs_changed": False,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="compare with saved result")
    mode.add_argument("--write", action="store_true", help="save the checked result")
    args = parser.parse_args()
    result = evaluate()
    if args.check and result != json.loads(SAVED.read_text(encoding="utf-8")):
        raise SystemExit("CQ-04 scope contrast differs from saved result")
    output = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.write:
        temporary = SAVED.with_suffix(".json.tmp")
        temporary.write_text(output, encoding="utf-8")
        temporary.replace(SAVED)
    print(output, end="")


if __name__ == "__main__":
    main()
