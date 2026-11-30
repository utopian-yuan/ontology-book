"""Contrast OWL functionality with SHACL's count on one synthetic work order.

All additions are made to fresh in-memory copies. In particular, the main
ontology does not declare ``targetsAsset`` functional and does not assert
that the two equipment IRIs denote different real-world individuals.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from owlrl import DeductiveClosure, OWLRL_Semantics
from owlrl.Namespaces import ERRNS
from pyshacl import validate
from rdflib import Graph, Namespace, OWL, RDF


HERE = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[3]
SAVED = HERE / "functional-vs-maxcount-results.json"
OB = Namespace("https://example.org/ontology-book/")
SH = Namespace("http://www.w3.org/ns/shacl#")
WORK_ORDER = OB["WO-04"]
EQUIPMENT_17 = OB["EQ-17"]
EQUIPMENT_18 = OB["EQ-18"]
EXTRA_TARGET = (WORK_ORDER, OB.targetsAsset, EQUIPMENT_18)
FUNCTIONAL = (OB.targetsAsset, RDF.type, OWL.FunctionalProperty)
DIFFERENT = (EQUIPMENT_17, OWL.differentFrom, EQUIPMENT_18)
SAME = (EQUIPMENT_17, OWL.sameAs, EQUIPMENT_18)


def case(*, extra_target: bool, functional: bool, different: bool, shapes: Graph) -> dict:
    data = Graph().parse(ROOT / "examples" / "shared" / "ontology" / "data.ttl", format="turtle")
    ontology = Graph().parse(ROOT / "examples" / "shared" / "ontology" / "ontology.ttl", format="turtle")
    if extra_target:
        data.add(EXTRA_TARGET)
    if functional:
        ontology.add(FUNCTIONAL)
    if different:
        data.add(DIFFERENT)

    asserted_targets = sorted(
        str(target).removeprefix(str(OB))
        for target in data.objects(WORK_ORDER, OB.targetsAsset)
    )
    if asserted_targets != (["EQ-17", "EQ-18"] if extra_target else ["EQ-17"]):
        raise AssertionError("Unexpected input work-order targets")
    if SAME in data or (DIFFERENT in data) != different or (FUNCTIONAL in ontology) != functional:
        raise AssertionError("A contrast axiom leaked into the wrong input")

    # Inspect the unexpanded data graph. This checks two RDF value nodes; it
    # does not treat owl:sameAs as an instruction to coalesce their IRIs.
    conforms, report, _ = validate(
        data,
        shacl_graph=shapes,
        inference="none",
        advanced=False,
        abort_on_first=False,
    )
    results = list(report.subjects(RDF.type, SH.ValidationResult))
    max_count_results = [
        node for node in results
        if report.value(node, SH.sourceConstraintComponent) == SH.MaxCountConstraintComponent
        and report.value(node, SH.focusNode) == WORK_ORDER
        and report.value(node, SH.resultPath) == OB.targetsAsset
    ]
    expected_violations = 1 if extra_target else 0
    if len(results) != expected_violations or len(max_count_results) != expected_violations:
        raise AssertionError("SHACL did not report the expected WO-04 cardinality result")

    expanded = Graph()
    expanded += data
    expanded += ontology
    if SAME in expanded:
        raise AssertionError("The equality must be inferred, not asserted")
    DeductiveClosure(OWLRL_Semantics).expand(expanded)
    errors = [
        str(expanded.value(node, ERRNS.error))
        for node in expanded.subjects(RDF.type, ERRNS.ErrorMessage)
    ]
    expected_same = extra_target and functional
    conflict_diagnostic = any("sameAs" in message and "differentFrom" in message for message in errors)
    if (SAME in expanded) != expected_same or conflict_diagnostic != different:
        raise AssertionError("OWL-RL functionality/equality result changed")
    if bool(errors) != different:
        raise AssertionError("Unexpected implementation-specific OWL-RL diagnostics")

    return {
        "asserted_targets": asserted_targets,
        "temporary_functional_axiom": functional,
        "temporary_differentFrom_axiom": different,
        "shacl_unexpanded": {
            "conforms": bool(conforms),
            "WO-04_maxCount_violations": len(max_count_results),
        },
        "owlrl": {
            "EQ-17_sameAs_EQ-18_inferred": SAME in expanded,
            "sameAs_differentFrom_diagnostic": conflict_diagnostic,
        },
    }


def report() -> dict:
    shapes = Graph().parse(ROOT / "examples" / "shared" / "ontology" / "shapes.ttl", format="turtle")
    return {
        "synthetic": True,
        "main_ontology_changed": False,
        "shacl_inference": "none",
        "cases": {
            "one_target": case(extra_target=False, functional=False, different=False, shapes=shapes),
            "two_targets_no_functional": case(extra_target=True, functional=False, different=False, shapes=shapes),
            "two_targets_functional": case(extra_target=True, functional=True, different=False, shapes=shapes),
            "two_targets_functional_different": case(extra_target=True, functional=True, different=True, shapes=shapes),
        },
        "boundary": "OWL-RL equality and its error nodes are version-specific local observations. SHACL checks the unexpanded input graph. The temporary functional and differentFrom axioms are teaching hypotheses, not approved facts or a production write gate.",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare with the saved teaching result")
    parser.add_argument("--write", action="store_true", help="save the reviewed teaching result")
    args = parser.parse_args()
    if args.check and args.write:
        parser.error("--check and --write are mutually exclusive")
    result = report()
    if args.check and result != json.loads(SAVED.read_text(encoding="utf-8")):
        raise SystemExit("Functionality/cardinality contrast differs from the saved result")
    if args.write:
        temporary = SAVED.with_suffix(".json.tmp")
        temporary.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        temporary.replace(SAVED)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
