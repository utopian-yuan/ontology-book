"""Show that a source snapshot date can change without changing this RDF graph.

This is an isolated counterfactual over the book's synthetic JSON. The mapping
deliberately does not turn the top-level snapshot_date into an RDF triple; the
fixed CQ-02 query separately hardcodes its date. No source or graph file is
modified by this script.
"""

from __future__ import annotations

import argparse
import json
import sys
from copy import deepcopy
from datetime import date
from pathlib import Path

from rdflib import Literal, Namespace
from rdflib.namespace import XSD
from rdflib.plugins.sparql import prepareQuery

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "examples" / "03-formalization" / "ch11-rdf"))
from build_graph import build_graph  # noqa: E402


HERE = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[3]
CASE = ROOT / "examples" / "shared" / "case"
SAVED = HERE / "snapshot-context-gap-results.json"
OB = Namespace("https://example.org/ontology-book/")


def report() -> dict:
    from sys import path as sys_path

    sys_path.insert(0, str(CASE))
    from answer_baseline import effective_procedures

    source = CASE / "records.json"
    source_bytes = source.read_bytes()
    original = json.loads(source_bytes)
    if original.get("synthetic") is not True or original["snapshot_date"] != "2026-03-05":
        raise ValueError("The teaching source snapshot has changed")

    shifted = deepcopy(original)
    shifted["snapshot_date"] = "2026-02-28"
    original_graph = build_graph(original)
    shifted_graph = build_graph(shifted)
    fixed_query = prepareQuery((HERE / "queries" / "cq02.rq").read_text(encoding="utf-8"))
    bound_query = prepareQuery(
        (HERE / "queries" / "cq02-parameterized.rq").read_text(encoding="utf-8")
    )

    def fixed_answer(graph) -> list[str]:
        return sorted(str(row.id) for row in graph.query(fixed_query))

    original_date = date.fromisoformat(original["snapshot_date"])
    shifted_date = date.fromisoformat(shifted["snapshot_date"])
    result = {
        "synthetic": True,
        "changed_source_field": "snapshot_date",
        "original_date": original_date.isoformat(),
        "shifted_date": shifted_date.isoformat(),
        "instance_graph_triples": len(original_graph),
        "rdf_graph_unchanged": set(original_graph) == set(shifted_graph),
        "snapshot_date_triple_in_graph": any(
            original_graph.triples((None, OB.snapshotDate, None))
        ),
        "json_answer_original": effective_procedures(original, "EQ-17", original_date),
        "json_answer_shifted": effective_procedures(shifted, "EQ-17", shifted_date),
        "fixed_rdf_answer_original": fixed_answer(original_graph),
        "fixed_rdf_answer_shifted": fixed_answer(shifted_graph),
        "bound_rdf_answer_shifted": sorted(
            str(row.id)
            for row in shifted_graph.query(
                bound_query,
                initBindings={
                    "asset": OB["EQ-17"],
                    "onDate": Literal(shifted_date.isoformat(), datatype=XSD.date),
                },
            )
        ),
        "entailment_used": False,
        "source_file_unchanged": source.read_bytes() == source_bytes,
    }
    if (
        result["instance_graph_triples"] != 64
        or result["rdf_graph_unchanged"] is not True
        or result["snapshot_date_triple_in_graph"] is not False
        or result["json_answer_original"] != ["PROC-07@r2"]
        or result["json_answer_shifted"] != ["PROC-07@r1"]
        or result["fixed_rdf_answer_original"] != ["PROC-07@r2"]
        or result["fixed_rdf_answer_shifted"] != ["PROC-07@r2"]
        or result["bound_rdf_answer_shifted"] != ["PROC-07@r1"]
        or result["entailment_used"] is not False
        or result["source_file_unchanged"] is not True
    ):
        raise AssertionError("The snapshot-context counterfactual changed")
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare with saved result")
    parser.add_argument("--write", action="store_true", help="save the checked result")
    args = parser.parse_args()
    if args.check and args.write:
        parser.error("--check and --write are mutually exclusive")

    result = report()
    if args.check and result != json.loads(SAVED.read_text(encoding="utf-8")):
        raise SystemExit("Snapshot-context result differs from the saved report")
    output = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.write:
        temporary = SAVED.with_suffix(".json.tmp")
        temporary.write_text(output, encoding="utf-8")
        temporary.replace(SAVED)
    print(output, end="")


if __name__ == "__main__":
    main()
