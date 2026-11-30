"""Compare fixed and bound CQ-02 queries on three synthetic inputs.

The parameterized query uses RDFLib 7.6.0 Graph.query(initBindings=...).
No ontology, entailment regime, remote endpoint, or real approval is involved.
"""

from __future__ import annotations

import argparse
import json
from datetime import date
from pathlib import Path

from rdflib import Graph, Literal, Namespace
from rdflib.namespace import XSD
from rdflib.plugins.sparql import prepareQuery


HERE = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[3]
CASE = ROOT / "examples" / "shared" / "case"
SAVED = HERE / "cq02-parameter-results.json"
OB = Namespace("https://example.org/ontology-book/")
CASES = (
    ("original", "EQ-17", date(2026, 3, 5), ["PROC-07@r2"]),
    ("other_asset", "EQ-18", date(2026, 3, 5), []),
    ("earlier_date", "EQ-17", date(2026, 2, 28), ["PROC-07@r1"]),
)


def check() -> dict:
    from sys import path as sys_path

    sys_path.insert(0, str(CASE))
    from answer_baseline import effective_procedures

    records = json.loads((CASE / "records.json").read_text(encoding="utf-8"))
    graph = Graph().parse(ROOT / "examples" / "shared" / "ontology" / "data.ttl", format="turtle")
    fixed_query = prepareQuery((HERE / "queries" / "cq02.rq").read_text(encoding="utf-8"))
    bound_query = prepareQuery(
        (HERE / "queries" / "cq02-parameterized.rq").read_text(encoding="utf-8")
    )
    results = []
    for name, asset_id, on_date, expected in CASES:
        bindings = {
            "asset": OB[asset_id],
            "onDate": Literal(on_date.isoformat(), datatype=XSD.date),
        }
        json_answer = effective_procedures(records, asset_id, on_date)
        fixed_answer = [str(row.id) for row in graph.query(fixed_query, initBindings=bindings)]
        bound_answer = [str(row.id) for row in graph.query(bound_query, initBindings=bindings)]
        if json_answer != expected or bound_answer != expected:
            raise AssertionError(f"JSON/SPARQL CQ-02 mismatch for {name}")
        results.append({
            "case": name,
            "asset_id": asset_id,
            "on_date": on_date.isoformat(),
            "expected": expected,
            "json_answer": json_answer,
            "fixed_query_with_unused_bindings": fixed_answer,
            "bound_query_answer": bound_answer,
            "fixed_query_matches_expected": fixed_answer == expected,
        })

    if [item["fixed_query_matches_expected"] for item in results] != [True, False, False]:
        raise AssertionError("The fixed-query contrast no longer exposes the hardcoded inputs")
    if len(graph) != 64:
        raise AssertionError("The teaching instance graph has changed")
    return {
        "synthetic": True,
        "instance_graph_triples": len(graph),
        "entailment_used": False,
        "binding_api": "RDFLib Graph.query(initBindings=...) on prepared queries",
        "cases": results,
        "main_files_changed": False,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare with saved result")
    parser.add_argument("--write", action="store_true", help="save the checked result")
    args = parser.parse_args()
    if args.check and args.write:
        parser.error("--check and --write are mutually exclusive")

    result = check()
    if args.check and result != json.loads(SAVED.read_text(encoding="utf-8")):
        raise SystemExit("CQ-02 parameter results differ from the saved report")
    output = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.write:
        temporary = SAVED.with_suffix(".json.tmp")
        temporary.write_text(output, encoding="utf-8")
        temporary.replace(SAVED)
    print(output, end="")


if __name__ == "__main__":
    main()
