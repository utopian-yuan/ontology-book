"""Compare one SHACL error with and without RDFS entailment.

The example is synthetic. A passing shape after inference does not make the
wrong target a real piece of equipment.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from owlrl import DeductiveClosure, RDFS_Semantics
from pyshacl import validate
from rdflib import Graph, Namespace, RDF


HERE = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[3]
SAVED = HERE / "validation-mode-results.json"
OB = Namespace("https://example.org/ontology-book/")
SH = Namespace("http://www.w3.org/ns/shacl#")
INFERRED_TYPE = (OB["CMP-17"], RDF.type, OB.Equipment)
TARGET_QUERY = """
PREFIX ob: <https://example.org/ontology-book/>
SELECT ?target WHERE { ob:WO-BAD-TYPE ob:targetsAsset ?target }
"""


def load_data() -> Graph:
    data = Graph().parse(ROOT / "examples" / "shared" / "ontology" / "data.ttl", format="turtle")
    data.parse(ROOT / "examples" / "shared" / "ontology" / "fixtures" / "wrong-target-type.ttl", format="turtle")
    return data


def validate_mode(mode: str) -> dict:
    data = load_data()
    shapes = Graph().parse(ROOT / "examples" / "shared" / "ontology" / "shapes.ttl", format="turtle")
    ontology = Graph().parse(ROOT / "examples" / "shared" / "ontology" / "ontology.ttl", format="turtle")
    conforms, report_graph, _ = validate(
        data,
        shacl_graph=shapes,
        ont_graph=ontology,
        inference=mode,
        advanced=False,
        abort_on_first=False,
    )
    violations = list(report_graph.subjects(RDF.type, SH.ValidationResult))
    return {
        "conforms": conforms,
        "violations": len(violations),
        "wrong_target_class_violation": any(
            (result, SH.focusNode, OB["WO-BAD-TYPE"]) in report_graph
            and (result, SH.resultPath, OB.targetsAsset) in report_graph
            and (result, SH.sourceConstraintComponent, SH.ClassConstraintComponent) in report_graph
            for result in violations
        ),
    }


def report() -> dict:
    data = load_data()
    direct_targets = [str(row.target).removeprefix(str(OB)) for row in data.query(TARGET_QUERY)]
    if direct_targets != ["CMP-17"]:
        raise ValueError("The direct query did not return the authored wrong target")
    if INFERRED_TYPE in data:
        raise ValueError("The wrong component is already explicitly typed as Equipment")
    combined = Graph()
    combined += data
    combined += Graph().parse(ROOT / "examples" / "shared" / "ontology" / "ontology.ttl", format="turtle")
    if INFERRED_TYPE in combined:
        raise ValueError("The ontology input already contains the target type")
    DeductiveClosure(RDFS_Semantics).expand(combined)
    if INFERRED_TYPE not in combined:
        raise ValueError("RDFS range did not infer the target type")

    without = validate_mode("none")
    with_rdfs = validate_mode("rdfs")
    if without != {
        "conforms": False,
        "violations": 1,
        "wrong_target_class_violation": True,
    } or with_rdfs != {
        "conforms": True,
        "violations": 0,
        "wrong_target_class_violation": False,
    }:
        raise ValueError("The SHACL comparison does not show the expected configuration effect")
    return {
        "synthetic": True,
        "fixture": "wrong-target-type.ttl",
        "direct_query_targets": direct_targets,
        "explicit_CMP-17_is_Equipment": False,
        "rdfs_entails_CMP-17_is_Equipment": True,
        "without_inference": without,
        "with_rdfs_inference": with_rdfs,
        "boundary": "Same authored data, ontology and shapes; only the inference setting changes. Validation success does not establish the business target's real identity.",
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
            raise SystemExit("SHACL inference comparison differs from the saved result")
    output = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.write:
        temporary = SAVED.with_suffix(".json.tmp")
        temporary.write_text(output, encoding="utf-8")
        temporary.replace(SAVED)
    print(output, end="")


if __name__ == "__main__":
    main()
