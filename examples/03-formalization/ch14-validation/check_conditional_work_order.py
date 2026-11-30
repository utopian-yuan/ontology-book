"""Compare an isolated hypothetical status-dependent SHACL Core shape.

The alternative shape is not imported into the book's published shapes.ttl.
Every case starts from an independent in-memory copy of the teaching data.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from pyshacl import validate
from rdflib import Graph, Literal, Namespace, RDF


HERE = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[3]
OUTPUT = HERE / "conditional-work-order-results.json"
OB = Namespace("https://example.org/ontology-book/")
SH = Namespace("http://www.w3.org/ns/shacl#")
ORDER = OB["WO-CONDITIONAL"]

CASES = {
    "open_missing_target": ("open", None),
    "closed_missing_target": ("closed", None),
    "open_valid_target": ("open", OB["EQ-17"]),
    "closed_wrong_target": ("closed", OB["CMP-17"]),
    "missing_status_valid_target": (None, OB["EQ-17"]),
    "unknown_status_valid_target": ("paused", OB["EQ-17"]),
}

EXPECTED = {
    "open_missing_target": (False, [("OrConstraintComponent", None)]),
    "closed_missing_target": (True, []),
    "open_valid_target": (True, []),
    "closed_wrong_target": (False, [("ClassConstraintComponent", "targetsAsset")]),
    "missing_status_valid_target": (False, [("MinCountConstraintComponent", "status")]),
    "unknown_status_valid_target": (False, [("InConstraintComponent", "status")]),
}


def check_case(status: str | None, target: object | None, shapes: Graph) -> dict:
    data = Graph().parse(ROOT / "examples" / "shared" / "ontology" / "data.ttl", format="turtle")
    data.add((ORDER, RDF.type, OB.WorkOrder))
    data.add((ORDER, OB.recordId, Literal("WO-CONDITIONAL")))
    data.add((ORDER, OB.assignedTo, OB["PER-01"]))
    if status is not None:
        data.add((ORDER, OB.status, Literal(status)))
    if target is not None:
        data.add((ORDER, OB.targetsAsset, target))

    conforms, report, _ = validate(
        data,
        shacl_graph=shapes,
        inference="none",
        advanced=False,
        abort_on_first=False,
    )
    violations = []
    for result in report.subjects(RDF.type, SH.ValidationResult):
        focus = report.value(result, SH.focusNode)
        if focus != ORDER:
            raise AssertionError(f"Unexpected failing focus node: {focus}")
        component = report.value(result, SH.sourceConstraintComponent)
        path = report.value(result, SH.resultPath)
        violations.append(
            (str(component).rsplit("#", 1)[-1], str(path).rsplit("/", 1)[-1] if path else None)
        )
    violations.sort(key=lambda item: (item[0], item[1] or ""))
    return {"conforms": bool(conforms), "violations": [[a, b] for a, b in violations]}


def report() -> dict:
    shapes = Graph().parse(HERE / "conditional-work-order-shape.ttl", format="turtle")
    cases = {name: check_case(status, target, shapes) for name, (status, target) in CASES.items()}
    for name, (expected_conforms, expected_violations) in EXPECTED.items():
        expected = {
            "conforms": expected_conforms,
            "violations": [[a, b] for a, b in expected_violations],
        }
        if cases[name] != expected:
            raise AssertionError(f"Unexpected conditional-shape result for {name}: {cases[name]}")
    return {
        "synthetic": True,
        "scope": "isolated SHACL Core shape and independent in-memory copies",
        "published_shape_changed": False,
        "hypothetical_policy": "status must be open or closed; only open requires a target; any supplied target is at most one Equipment",
        "cases": cases,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare with the saved teaching result")
    parser.add_argument("--write", action="store_true", help="save the reviewed teaching result")
    args = parser.parse_args()
    if args.check and args.write:
        parser.error("--check and --write are mutually exclusive")
    result = report()
    if args.check:
        if json.loads(OUTPUT.read_text(encoding="utf-8")) != result:
            raise SystemExit("Conditional work-order shape differs from the saved teaching result")
    elif args.write:
        temporary = OUTPUT.with_suffix(".json.tmp")
        temporary.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        temporary.replace(OUTPUT)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
