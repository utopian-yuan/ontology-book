"""Show that the current WorkOrder shape does not filter by status.

Both cases are synthetic, run on separate in-memory copies, and use SHACL Core
without pre-inference. They do not define a new business rule for closed orders.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from pyshacl import validate
from rdflib import Graph, Literal, Namespace, RDF


HERE = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[3]
OUTPUT = HERE / "work-order-status-scope-results.json"
OB = Namespace("https://example.org/ontology-book/")
SH = Namespace("http://www.w3.org/ns/shacl#")
ORDER = OB["WO-STATUS-SCOPE"]


def check_status(status: str) -> dict:
    data = Graph().parse(ROOT / "examples" / "shared" / "ontology" / "data.ttl", format="turtle")
    shapes = Graph().parse(ROOT / "examples" / "shared" / "ontology" / "shapes.ttl", format="turtle")
    data.add((ORDER, RDF.type, OB.WorkOrder))
    data.add((ORDER, OB.recordId, Literal("WO-STATUS-SCOPE")))
    data.add((ORDER, OB.assignedTo, OB["PER-01"]))
    data.add((ORDER, OB.status, Literal(status)))

    conforms, report, _ = validate(
        data,
        shacl_graph=shapes,
        inference="none",
        advanced=False,
        abort_on_first=False,
    )
    results = list(report.subjects(RDF.type, SH.ValidationResult))
    if conforms or len(results) != 1:
        raise AssertionError(f"Expected one violation for {status}, got {len(results)}")
    result = results[0]
    if (
        (result, SH.focusNode, ORDER) not in report
        or (result, SH.resultPath, OB.targetsAsset) not in report
        or (result, SH.sourceConstraintComponent, SH.MinCountConstraintComponent) not in report
    ):
        raise AssertionError(f"The {status} failure is not the missing-target violation")
    return {
        "conforms": False,
        "violation_count": 1,
        "focus": "WO-STATUS-SCOPE",
        "constraint": "MinCountConstraintComponent",
    }


def report() -> dict:
    cases = {status: check_status(status) for status in ("open", "closed")}
    if cases["open"] != cases["closed"]:
        raise AssertionError("The current shape unexpectedly distinguishes work-order status")
    return {
        "synthetic": True,
        "validation_mode": "SHACL Core, no pre-inference, base data plus one in-memory order",
        "cases": cases,
        "status_filtered_policy_implemented": False,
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
        saved = json.loads(OUTPUT.read_text(encoding="utf-8"))
        if saved != result:
            raise SystemExit("Work-order status scope differs from the saved teaching result")
    elif args.write:
        temporary = OUTPUT.with_suffix(".json.tmp")
        temporary.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        temporary.replace(OUTPUT)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
