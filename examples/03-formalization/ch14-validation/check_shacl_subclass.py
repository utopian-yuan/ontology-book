"""Show SHACL Core's class-path checks without RDFS pre-inference.

All three variants reuse the book's authored data and shapes. A subclass edge
in the data graph changes sh:class and sh:targetClass behavior; the same edge
only in the shapes graph does not. No extra ontology graph is supplied.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from pyshacl import validate
from rdflib import Graph, Namespace, RDF, RDFS


HERE = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[3]
SAVED = HERE / "shacl-subclass-results.json"
OB = Namespace("https://example.org/ontology-book/")
SH = Namespace("http://www.w3.org/ns/shacl#")


def load_data() -> Graph:
    return Graph().parse(ROOT / "examples" / "shared" / "ontology" / "data.ttl", format="turtle")


def load_shapes() -> Graph:
    return Graph().parse(ROOT / "examples" / "shared" / "ontology" / "shapes.ttl", format="turtle")


def validate_case(data: Graph, shapes: Graph, node: str, parent: str) -> dict:
    direct_parent_type = (OB[node], RDF.type, OB[parent])
    if direct_parent_type in data:
        raise ValueError(f"{node} was already directly typed as {parent}")
    conforms, report_graph, _ = validate(
        data,
        shacl_graph=shapes,
        inference="none",
        advanced=False,
        abort_on_first=False,
    )
    if direct_parent_type in data:
        raise ValueError("Validation added a parent type to the authored input")
    violations = sorted(
        (
            (
                str(report_graph.value(result, SH.focusNode)).removeprefix(str(OB)),
                str(report_graph.value(result, SH.sourceConstraintComponent)).removeprefix(str(SH)),
            )
            for result in report_graph.subjects(RDF.type, SH.ValidationResult)
        )
    )
    return {
        "conforms": conforms,
        "direct_parent_type_in_input": False,
        "violations": [
            {"focus": focus, "constraint": constraint}
            for focus, constraint in violations
        ],
    }


def class_constraint_case(edge_location: str) -> dict:
    data, shapes = load_data(), load_shapes()
    data.remove((OB["EQ-17"], RDF.type, OB.Equipment))
    data.add((OB["EQ-17"], RDF.type, OB.Pump))
    edge = (OB.Pump, RDFS.subClassOf, OB.Equipment)
    if edge_location == "data_graph":
        data.add(edge)
    elif edge_location == "shapes_graph_only":
        shapes.add(edge)
    return validate_case(data, shapes, "EQ-17", "Equipment")


def target_class_case(edge_location: str) -> dict:
    data, shapes = load_data(), load_shapes()
    data.parse(ROOT / "examples" / "shared" / "ontology" / "fixtures" / "missing-target.ttl", format="turtle")
    data.remove((OB["WO-BAD-MISSING"], RDF.type, OB.WorkOrder))
    data.add((OB["WO-BAD-MISSING"], RDF.type, OB.SpecialWorkOrder))
    edge = (OB.SpecialWorkOrder, RDFS.subClassOf, OB.WorkOrder)
    if edge_location == "data_graph":
        data.add(edge)
    elif edge_location == "shapes_graph_only":
        shapes.add(edge)
    return validate_case(data, shapes, "WO-BAD-MISSING", "WorkOrder")


def report() -> dict:
    placements = ("no_subclass", "data_graph", "shapes_graph_only")
    class_cases = {placement: class_constraint_case(placement) for placement in placements}
    target_cases = {placement: target_class_case(placement) for placement in placements}
    expected_class_violations = [
        {"focus": work_order, "constraint": "ClassConstraintComponent"}
        for work_order in ("WO-04", "WO-05")
    ]
    if (
        [class_cases[placement]["conforms"] for placement in placements]
        != [False, True, False]
        or [class_cases[placement]["violations"] for placement in placements]
        != [expected_class_violations, [], expected_class_violations]
        or [target_cases[placement]["conforms"] for placement in placements]
        != [True, False, True]
        or [target_cases[placement]["violations"] for placement in placements]
        != [[], [{"focus": "WO-BAD-MISSING", "constraint": "MinCountConstraintComponent"}], []]
    ):
        raise ValueError("SHACL subclass-path comparison differs from the expected mechanism")
    return {
        "synthetic": True,
        "inference": "none",
        "extra_ontology_graph": False,
        "class_constraint": class_cases,
        "target_class": target_cases,
        "boundary": "SHACL Core follows subclass edges present in the data graph. This does not establish direct parent-type registration or real-world identity.",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare with the saved teaching result")
    parser.add_argument("--write", action="store_true", help="update the saved teaching result")
    args = parser.parse_args()
    if args.check and args.write:
        parser.error("--check and --write are mutually exclusive")
    result = report()
    if args.check and result != json.loads(SAVED.read_text(encoding="utf-8")):
        raise SystemExit("SHACL subclass comparison differs from the saved result")
    output = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.write:
        temporary = SAVED.with_suffix(".json.tmp")
        temporary.write_text(output, encoding="utf-8")
        temporary.replace(SAVED)
    print(output, end="")


if __name__ == "__main__":
    main()
