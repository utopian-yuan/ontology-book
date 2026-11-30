"""Show why removing an ontology class needs a data and validation migration.

All changes are made to in-memory copies of the teaching graphs.  The proposed
replacement shape covers only the example's two status codes; it is not a
release-ready migration for an enterprise procedure system.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from pyshacl import validate
from rdflib import Graph, Literal, Namespace, OWL, RDF, XSD


HERE = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[3]
ONTOLOGY = ROOT / "examples" / "shared" / "ontology"
QUERIES = ROOT / "examples" / "03-formalization" / "ch13-sparql" / "queries"
SAVED = HERE / "class-migration-results.json"
OB = Namespace("https://example.org/ontology-book/")
SH = Namespace("http://www.w3.org/ns/shacl#")
OLD = OB.ApprovedRevision
OLD_SHAPE = OB.ApprovedRevisionShape
NEW_SHAPE = OB.ProcedureRevisionMigrationShape
R2 = OB["PROC-07@r2"]

def copy_graph(source: Graph) -> Graph:
    result = Graph()
    for triple in source:
        result.add(triple)
    return result


def short(node: object) -> str:
    return str(node).removeprefix(str(OB))


def assessment(ontology: Graph, data: Graph, shapes: Graph) -> dict:
    conforms, report, _ = validate(
        data,
        shacl_graph=shapes,
        inference="none",
        advanced=False,
        abort_on_first=False,
    )
    results = list(report.subjects(RDF.type, SH.ValidationResult))
    old_types = sorted(short(node) for node in data.subjects(RDF.type, OLD))
    revisions = sorted(short(node) for node in data.subjects(RDF.type, OB.ProcedureRevision))
    return {
        "old_class_declared": (OLD, RDF.type, OWL.Class) in ontology,
        "old_class_deprecated": (OLD, OWL.deprecated, Literal(True, datatype=XSD.boolean)) in ontology,
        "old_instance_types": old_types,
        "old_shape_focus_candidates": len(old_types) if (OLD_SHAPE, SH.targetClass, OLD) in shapes else 0,
        "replacement_shape_focus_candidates": len(revisions)
        if (NEW_SHAPE, SH.targetClass, OB.ProcedureRevision) in shapes else 0,
        "shacl_conforms": conforms,
        "shacl_violation_count": len(results),
        "shacl_violation_focus": sorted({
            short(node)
            for result in results
            for node in report.objects(result, SH.focusNode)
        }),
        "CQ-02_answer": [
            str(row.id)
            for row in data.query((QUERIES / "cq02.rq").read_text(encoding="utf-8"))
        ],
    }


def report() -> dict:
    ontology = Graph().parse(ONTOLOGY / "ontology.ttl", format="turtle")
    data = Graph().parse(ONTOLOGY / "data.ttl", format="turtle")
    shapes = Graph().parse(ONTOLOGY / "shapes.ttl", format="turtle")
    if (OLD, RDF.type, OWL.Class) not in ontology or (
        OLD_SHAPE, SH.targetClass, OLD
    ) not in shapes:
        raise ValueError("The teaching class or its shape has changed")

    deprecated = copy_graph(ontology)
    deprecated.add((OLD, OWL.deprecated, Literal(True, datatype=XSD.boolean)))

    no_declaration = copy_graph(ontology)
    no_declaration.remove((OLD, None, None))

    no_old_types = copy_graph(data)
    no_old_types.remove((None, RDF.type, OLD))
    missing_date = copy_graph(no_old_types)
    missing_date.remove((R2, OB.effectiveFrom, None))

    migrated_shapes = copy_graph(shapes)
    for property_shape in list(migrated_shapes.objects(OLD_SHAPE, SH.property)):
        migrated_shapes.remove((property_shape, None, None))
    migrated_shapes.remove((OLD_SHAPE, None, None))
    migrated_shapes.parse(HERE / "approved-revision-migration-shape.ttl", format="turtle")

    cases = {
        "baseline": assessment(ontology, data, shapes),
        "mark_deprecated_only": assessment(deprecated, data, shapes),
        "remove_definition_only": assessment(no_declaration, data, shapes),
        "remove_definition_and_types_keep_old_shape": assessment(no_declaration, no_old_types, shapes),
        "same_with_missing_r2_date": assessment(no_declaration, missing_date, shapes),
        "replacement_shape_on_migrated_data": assessment(no_declaration, no_old_types, migrated_shapes),
        "replacement_shape_catches_missing_date": assessment(no_declaration, missing_date, migrated_shapes),
    }
    if (
        cases["baseline"]["old_instance_types"] != ["PROC-07@r1", "PROC-07@r2"]
        or cases["baseline"]["old_shape_focus_candidates"] != 2
        or cases["baseline"]["CQ-02_answer"] != ["PROC-07@r2"]
        or not cases["baseline"]["shacl_conforms"]
        or not cases["mark_deprecated_only"]["old_class_deprecated"]
        or cases["mark_deprecated_only"]["old_shape_focus_candidates"] != 2
        or cases["mark_deprecated_only"]["CQ-02_answer"] != ["PROC-07@r2"]
        or not cases["mark_deprecated_only"]["shacl_conforms"]
        or cases["remove_definition_only"]["old_class_declared"]
        or cases["remove_definition_only"]["old_shape_focus_candidates"] != 2
        or cases["remove_definition_only"]["old_instance_types"] != ["PROC-07@r1", "PROC-07@r2"]
        or not cases["remove_definition_only"]["shacl_conforms"]
        or cases["remove_definition_and_types_keep_old_shape"]["old_shape_focus_candidates"] != 0
        or cases["remove_definition_and_types_keep_old_shape"]["CQ-02_answer"] != ["PROC-07@r2"]
        or not cases["remove_definition_and_types_keep_old_shape"]["shacl_conforms"]
        or cases["same_with_missing_r2_date"]["old_shape_focus_candidates"] != 0
        or not cases["same_with_missing_r2_date"]["shacl_conforms"]
        or cases["same_with_missing_r2_date"]["CQ-02_answer"] != []
        or cases["replacement_shape_on_migrated_data"]["replacement_shape_focus_candidates"] != 3
        or not cases["replacement_shape_on_migrated_data"]["shacl_conforms"]
        or cases["replacement_shape_on_migrated_data"]["CQ-02_answer"] != ["PROC-07@r2"]
        or cases["replacement_shape_catches_missing_date"]["shacl_conforms"]
        or cases["replacement_shape_catches_missing_date"]["shacl_violation_count"] != 1
        or "PROC-07@r2" not in cases["replacement_shape_catches_missing_date"]["shacl_violation_focus"]
    ):
        raise ValueError("The class-migration teaching contrast changed")

    return {
        "synthetic": True,
        "source_files_changed": False,
        "cases": cases,
        "boundary": "The replacement shape is a local two-status proposal. owl:deprecated is an annotation, not automatic data migration. This script does not rewrite build_graph.py, the old mapping contract, module files, documentation, or released ontology versions; it does not prove backward compatibility for external clients.",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare with the saved result")
    parser.add_argument("--write", action="store_true", help="save the verified result")
    args = parser.parse_args()
    if args.check and args.write:
        parser.error("--check and --write are mutually exclusive")

    result = report()
    if args.check and result != json.loads(SAVED.read_text(encoding="utf-8")):
        raise SystemExit("Class migration differs from the saved result")
    output = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.write:
        temporary = SAVED.with_suffix(".json.tmp")
        temporary.write_text(output, encoding="utf-8")
        temporary.replace(SAVED)
    print(output, end="")


if __name__ == "__main__":
    main()
