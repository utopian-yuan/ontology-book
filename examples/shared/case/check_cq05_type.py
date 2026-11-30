"""Check that CQ-05's JSON and SPARQL paths both require a replacement event.

The counterfactual changes only EVT-04's type in separate in-memory copies.
It does not change the saved teaching records or published RDF example.
"""

from __future__ import annotations

import argparse
import json
from copy import deepcopy
from pathlib import Path

from rdflib import Graph, Namespace, RDF

from answer_baseline import answers_from_report, explain_all


HERE = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[3]
ONTOLOGY = ROOT / "examples" / "shared" / "ontology"
QUERIES = ROOT / "examples" / "03-formalization" / "ch13-sparql" / "queries"
SAVED = HERE / "cq05-type-results.json"
OB = Namespace("https://example.org/ontology-book/")
ANSWER_KEY = "CQ-05_component_events"


def json_answer(records: dict) -> list[str]:
    return answers_from_report(explain_all(records, "in-memory teaching input"))[ANSWER_KEY]


def sparql_answer(graph: Graph) -> list[str]:
    query = (QUERIES / "cq05.rq").read_text(encoding="utf-8")
    return [str(row.id) for row in graph.query(query)]


def evaluate() -> dict:
    records = json.loads((HERE / "records.json").read_text(encoding="utf-8"))
    graph = Graph().parse(ONTOLOGY / "data.ttl", format="turtle")
    event = next(row for row in records["events"] if row["id"] == "EVT-04")
    rdf_event = OB["EVT-04"]
    replacement_type = (rdf_event, RDF.type, OB.ComponentReplacement)
    if event["type"] != "component_replacement" or replacement_type not in graph:
        raise AssertionError("CQ-05 baseline must identify EVT-04 as a replacement")

    changed_records = deepcopy(records)
    next(row for row in changed_records["events"] if row["id"] == "EVT-04")["type"] = "inspection"
    changed_graph = Graph()
    for triple in graph:
        changed_graph.add(triple)
    changed_graph.remove(replacement_type)
    changed_graph.add((rdf_event, RDF.type, OB.InspectionEvent))

    original = {"json": json_answer(records), "sparql": sparql_answer(graph)}
    type_changed = {"json": json_answer(changed_records), "sparql": sparql_answer(changed_graph)}
    if original != {"json": ["EVT-04"], "sparql": ["EVT-04"]}:
        raise AssertionError(f"CQ-05 original answer differs: {original!r}")
    if type_changed != {"json": [], "sparql": []}:
        raise AssertionError(f"CQ-05 type-only counterfactual differs: {type_changed!r}")
    return {
        "synthetic": True,
        "question": "CQ-05: replacement events on 2026-03-04 involving EQ-17 and CMP-17",
        "original_answers": original,
        "type_changed_in_memory": {
            "only_change": "EVT-04 type: component_replacement -> inspection; RDF type: ComponentReplacement -> InspectionEvent",
            "answers": type_changed,
        },
        "boundary": "Two isolated copies demonstrate the question predicate, not a mapped new event category, source review, or permission to create a task.",
        "saved_inputs_changed": False,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare with saved result")
    parser.add_argument("--write", action="store_true", help="save the checked result")
    args = parser.parse_args()
    if args.check and args.write:
        parser.error("--check and --write are mutually exclusive")

    result = evaluate()
    if args.check and result != json.loads(SAVED.read_text(encoding="utf-8")):
        raise SystemExit("CQ-05 type contrast differs from the saved result")
    output = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.write:
        temporary = SAVED.with_suffix(".json.tmp")
        temporary.write_text(output, encoding="utf-8")
        temporary.replace(SAVED)
    print(output, end="")


if __name__ == "__main__":
    main()
