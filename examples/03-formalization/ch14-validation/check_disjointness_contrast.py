"""Contrast a range entailment with one temporary OWL-RL disjointness axiom.

The axiom is a teaching hypothesis added to an in-memory graph. This script
does not change the main ontology or establish that the two classes are
disjoint in a real equipment register.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from owlrl import DeductiveClosure, OWLRL_Semantics
from owlrl.Namespaces import ERRNS
from rdflib import Graph, Namespace, OWL, RDF


HERE = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[3]
SAVED = HERE / "disjointness-contrast-results.json"
OB = Namespace("https://example.org/ontology-book/")
COMPONENT = (OB["CMP-17"], RDF.type, OB.Component)
EQUIPMENT = (OB["CMP-17"], RDF.type, OB.Equipment)
WRONG_TARGET = (OB["WO-BAD-TYPE"], OB.targetsAsset, OB["CMP-17"])
DISJOINT = (OB.Component, OWL.disjointWith, OB.Equipment)


def run_case(*, wrong_target: bool, disjointness: bool) -> dict:
    graph = Graph().parse(ROOT / "examples" / "shared" / "ontology" / "ontology.ttl", format="turtle")
    graph.parse(ROOT / "examples" / "shared" / "ontology" / "data.ttl", format="turtle")
    if wrong_target:
        graph.parse(ROOT / "examples" / "shared" / "ontology" / "fixtures" / "wrong-target-type.ttl", format="turtle")
    if disjointness:
        graph.add(DISJOINT)

    if COMPONENT not in graph or EQUIPMENT in graph:
        raise ValueError("The source graph no longer starts with only the component type")
    if (WRONG_TARGET in graph) != wrong_target or (DISJOINT in graph) != disjointness:
        raise ValueError("The contrast inputs were not isolated as intended")

    DeductiveClosure(OWLRL_Semantics).expand(graph)
    errors = [
        str(graph.value(node, ERRNS.error))
        for node in graph.subjects(RDF.type, ERRNS.ErrorMessage)
    ]
    correct_diagnostic = any(
        all(str(iri) in message for iri in (OB.Component, OB.Equipment, OB["CMP-17"]))
        for message in errors
    )
    expected_type = wrong_target
    expected_errors = 1 if wrong_target and disjointness else 0
    if (EQUIPMENT in graph) != expected_type or len(errors) != expected_errors:
        raise ValueError("OWL-RL entailment or diagnostic differs from the contrast")
    if correct_diagnostic != bool(expected_errors):
        raise ValueError("OWL-RL did not identify the expected disjoint classes and individual")

    return {
        "CMP-17_explicitly_Component": True,
        "CMP-17_Equipment_after_owlrl": EQUIPMENT in graph,
        "owlrl_error_messages": len(errors),
        "error_identifies_CMP-17_and_both_classes": correct_diagnostic,
    }


def report() -> dict:
    cases = {
        "clean_without_disjointness": run_case(wrong_target=False, disjointness=False),
        "wrong_without_disjointness": run_case(wrong_target=True, disjointness=False),
        "clean_with_disjointness": run_case(wrong_target=False, disjointness=True),
        "wrong_with_disjointness": run_case(wrong_target=True, disjointness=True),
    }
    return {
        "synthetic": True,
        "main_ontology_changed": False,
        "temporary_axiom": "Component owl:disjointWith Equipment",
        "cases": cases,
        "boundary": "OWL-RL 7.6.2 emits one implementation-specific error node only for the wrong target with this temporary axiom. Its absence in the other three cases is not a complete consistency proof; the axiom's business truth is unreviewed.",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare with the saved teaching result")
    parser.add_argument("--write", action="store_true", help="save the verified teaching result")
    args = parser.parse_args()
    if args.check and args.write:
        parser.error("--check and --write are mutually exclusive")

    result = report()
    if args.check and result != json.loads(SAVED.read_text(encoding="utf-8")):
        raise SystemExit("Disjointness contrast differs from the saved result")
    output = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.write:
        temporary = SAVED.with_suffix(".json.tmp")
        temporary.write_text(output, encoding="utf-8")
        temporary.replace(SAVED)
    print(output, end="")


if __name__ == "__main__":
    main()
