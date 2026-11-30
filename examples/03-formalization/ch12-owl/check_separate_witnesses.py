"""Contrast two independent OWL existentials with one shared FOL witness.

This is an original, isolated teaching graph inspired by the public IOF 202603
MaintenanceWorkOrderRecord term page. It does not load or map the IOF ontology.
See https://spec.industrialontologies.org/portal/release/202603/maintenance/MaintenanceWorkOrderRecord.html
and https://www.w3.org/TR/owl2-direct-semantics/#Class_Expressions.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from owlrl import DeductiveClosure, OWLRL_Semantics
from rdflib import BNode, Graph, Namespace, OWL, RDF
from rdflib.collection import Collection


HERE = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[3]
SAVED = HERE / "separate-witnesses-results.json"
DEMO = Namespace("https://example.org/ontology-book/separate-witnesses/")
RECORD = DEMO["WO-DEMO-1"]
PROCESS_A = DEMO["PROCESS-A"]
PROCESS_B = DEMO["PROCESS-B"]


def _some(graph: Graph, property_iri) -> BNode:
    restriction = BNode()
    graph.add((restriction, RDF.type, OWL.Restriction))
    graph.add((restriction, OWL.onProperty, property_iri))
    graph.add((restriction, OWL.someValuesFrom, DEMO.MaintenanceProcess))
    return restriction


def model_fragment() -> Graph:
    """Build only the pair of existentials, with all IRIs local to this demo."""
    graph = Graph()
    graph.bind("demo", DEMO)
    members = BNode()
    Collection(
        graph,
        members,
        [
            DEMO.InformationContentEntity,
            _some(graph, DEMO.describes),
            _some(graph, DEMO.isInputOf),
        ],
    )
    intersection = BNode()
    graph.add((intersection, OWL.intersectionOf, members))
    graph.add((DEMO.DemoWorkOrderRecord, OWL.equivalentClass, intersection))
    return graph


def scenario(name: str) -> dict:
    graph = model_fragment()
    graph.add((RECORD, RDF.type, DEMO.InformationContentEntity))
    graph.add((PROCESS_A, RDF.type, DEMO.MaintenanceProcess))
    graph.add((PROCESS_B, RDF.type, DEMO.MaintenanceProcess))
    graph.add((RECORD, DEMO.describes, PROCESS_A))
    if name == "same_process":
        graph.add((RECORD, DEMO.isInputOf, PROCESS_A))
    elif name == "separate_processes":
        graph.add((RECORD, DEMO.isInputOf, PROCESS_B))
        graph.add((PROCESS_A, OWL.differentFrom, PROCESS_B))
    elif name != "missing_input":
        raise ValueError(f"Unknown scenario: {name}")

    # This finite interpretation has exactly the named processes and links
    # above. It is separate from OWL's open-world entailment over the RDF graph.
    maintenance_processes = set(graph.subjects(RDF.type, DEMO.MaintenanceProcess))
    described = set(graph.objects(RECORD, DEMO.describes)) & maintenance_processes
    inputs = set(graph.objects(RECORD, DEMO.isInputOf)) & maintenance_processes
    is_information_record = (
        RECORD, RDF.type, DEMO.InformationContentEntity
    ) in graph
    finite_owl_fragment = is_information_record and bool(described) and bool(inputs)
    finite_shared_witness = is_information_record and bool(described & inputs)
    explicitly_different = (PROCESS_A, OWL.differentFrom, PROCESS_B) in graph
    before = (RECORD, RDF.type, DEMO.DemoWorkOrderRecord) in graph
    DeductiveClosure(OWLRL_Semantics).expand(graph)

    return {
        "describes": sorted(str(value).rsplit("/", 1)[-1] for value in described),
        "is_input_of": sorted(str(value).rsplit("/", 1)[-1] for value in inputs),
        "processes_explicitly_different": explicitly_different,
        "finite_interpretation": {
            "independent_existentials_satisfied": finite_owl_fragment,
            "shared_witness_condition_satisfied": finite_shared_witness,
        },
        "demo_class_type_before_owlrl": before,
        "demo_class_type_after_owlrl": (
            RECORD, RDF.type, DEMO.DemoWorkOrderRecord
        ) in graph,
    }


def report() -> dict:
    cases = {
        name: scenario(name)
        for name in ("same_process", "separate_processes", "missing_input")
    }
    if [case["demo_class_type_after_owlrl"] for case in cases.values()] != [
        True, True, False
    ]:
        raise RuntimeError("The local OWL-RL contrast no longer matches its premise")
    if [
        case["finite_interpretation"]["shared_witness_condition_satisfied"]
        for case in cases.values()
    ] != [True, False, False]:
        raise RuntimeError("The finite-model shared-witness contrast changed")
    return {
        "synthetic": True,
        "external_iof_ontology_loaded": False,
        "main_ontology_or_data_changed": False,
        "class_expression": (
            "InformationContentEntity and (describes some MaintenanceProcess) "
            "and (isInputOf some MaintenanceProcess)"
        ),
        "comparison": (
            "The independent existentials admit different process witnesses. "
            "The finite shared-witness condition uses one process for both "
            "relations. OWL-RL classification is shown only for this local "
            "fragment; missing_input is not a proof that no process exists "
            "in the open world."
        ),
        "cases": cases,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare with saved result")
    parser.add_argument("--write", action="store_true", help="save result after review")
    args = parser.parse_args()
    if args.check and args.write:
        parser.error("--check and --write are mutually exclusive")
    result = report()
    if args.check and json.loads(SAVED.read_text(encoding="utf-8")) != result:
        raise SystemExit("Separate-witness result differs from the saved report")
    output = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.write:
        temporary = SAVED.with_suffix(".json.tmp")
        temporary.write_text(output, encoding="utf-8")
        temporary.replace(SAVED)
    print(output, end="")


if __name__ == "__main__":
    main()
