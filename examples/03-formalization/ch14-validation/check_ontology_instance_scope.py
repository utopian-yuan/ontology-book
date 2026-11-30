"""Show which instance typing reaches pySHACL from an extra ontology graph.

All three cases use the same synthetic work order and published shapes. Only
the placement/OWL annotation of its target's type assertion changes. The
comparison is intentionally tied to the book's pinned pySHACL version.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from pyshacl import validate
from rdflib import Graph, Namespace, RDF


HERE = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[3]
SAVED = HERE / "ontology-instance-scope-results.json"
OB = Namespace("https://example.org/ontology-book/")
SH = Namespace("http://www.w3.org/ns/shacl#")
INPUT = """
@prefix ob: <https://example.org/ontology-book/> .
ob:WO-ONT-REF a ob:WorkOrder ;
    ob:targetsAsset ob:EQ-ONT ;
    ob:assignedTo ob:PER-ONT .
ob:PER-ONT a ob:Person .
"""
TYPE = """
@prefix ob: <https://example.org/ontology-book/> .
ob:EQ-ONT a ob:Equipment .
"""
NAMED_TYPE = """
@prefix ob: <https://example.org/ontology-book/> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
ob:EQ-ONT a ob:Equipment, owl:NamedIndividual .
"""


def graph(text: str) -> Graph:
    return Graph().parse(data=text, format="turtle")


def validate_case(data: Graph, ontology: Graph, shapes: Graph) -> dict:
    conforms, report, _ = validate(
        data,
        ont_graph=ontology,
        shacl_graph=shapes,
        inference="none",
        advanced=False,
        abort_on_first=False,
    )
    violations = sorted(
        (
            str(report.value(result, SH.focusNode)).removeprefix(str(OB)),
            str(report.value(result, SH.resultPath)).removeprefix(str(OB)),
            str(report.value(result, SH.sourceConstraintComponent)).removeprefix(str(SH)),
        )
        for result in report.subjects(RDF.type, SH.ValidationResult)
    )
    return {
        "conforms": conforms,
        "violations": [
            {"focus": focus, "path": path, "constraint": constraint}
            for focus, path, constraint in violations
        ],
    }


def report() -> dict:
    data = graph(INPUT)
    base_ontology = Graph().parse(ROOT / "examples" / "shared" / "ontology" / "ontology.ttl", format="turtle")
    shapes = Graph().parse(ROOT / "examples" / "shared" / "ontology" / "shapes.ttl", format="turtle")
    target_type = (OB["EQ-ONT"], RDF.type, OB.Equipment)
    if target_type in data or target_type in base_ontology:
        raise ValueError("The target type must be absent from the starting graphs")

    plain_ontology = base_ontology + graph(TYPE)
    typed_data = data + graph(TYPE)
    named_ontology = base_ontology + graph(NAMED_TYPE)
    cases = {
        "ordinary_type_in_ontology_only": validate_case(data, plain_ontology, shapes),
        "ordinary_type_in_data": validate_case(typed_data, base_ontology, shapes),
        "named_individual_in_ontology": validate_case(data, named_ontology, shapes),
    }
    expected_violation = {
        "focus": "WO-ONT-REF",
        "path": "targetsAsset",
        "constraint": "ClassConstraintComponent",
    }
    if cases != {
        "ordinary_type_in_ontology_only": {
            "conforms": False,
            "violations": [expected_violation],
        },
        "ordinary_type_in_data": {"conforms": True, "violations": []},
        "named_individual_in_ontology": {"conforms": True, "violations": []},
    }:
        raise ValueError("The ontology/data placement contrast differs from the expected behavior")
    if target_type in data or target_type in base_ontology:
        raise ValueError("The validation mutated the starting graphs")
    return {
        "synthetic": True,
        "data_input": "WO-ONT-REF targetsAsset EQ-ONT; PER-ONT is a Person",
        "shape": "WorkOrderShape requires targetsAsset to be an Equipment",
        "inference": "none",
        "cases": cases,
        "starting_graphs_unchanged": True,
        "boundary": "pySHACL 0.40.1 ontology inoculation is not a plain union of all instance triples. These outcomes do not prove any real asset identity or other validator's behavior.",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare with the saved teaching result")
    parser.add_argument("--write", action="store_true", help="update the saved teaching result")
    args = parser.parse_args()
    if args.check and args.write:
        parser.error("--check and --write are mutually exclusive")
    result = report()
    if args.check:
        saved = json.loads(SAVED.read_text(encoding="utf-8"))
        if result != saved:
            raise SystemExit("Ontology/data instance-scope comparison differs from the saved result")
    output = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.write:
        temporary = SAVED.with_suffix(".json.tmp")
        temporary.write_text(output, encoding="utf-8")
        temporary.replace(SAVED)
    print(output, end="")


if __name__ == "__main__":
    main()
