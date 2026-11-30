"""Validate the base, two failures, and a repair with SHACL Core.

This deliberately uses no inference and no extra ontology graph. The result is
about the supplied data graph, not the truth of a real business record.
"""

from __future__ import annotations

import json
from pathlib import Path

from pyshacl import validate
from rdflib import Graph, Namespace, RDF


HERE = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[3]
SH = Namespace("http://www.w3.org/ns/shacl#")
OB = Namespace("https://example.org/ontology-book/")
CASES = (
    ("valid-base", None, True, None, None),
    (
        "missing-target",
        ROOT / "examples" / "shared" / "ontology" / "fixtures" / "missing-target.ttl",
        False,
        OB["WO-BAD-MISSING"],
        SH.MinCountConstraintComponent,
    ),
    (
        "wrong-target-type",
        ROOT / "examples" / "shared" / "ontology" / "fixtures" / "wrong-target-type.ttl",
        False,
        OB["WO-BAD-TYPE"],
        SH.ClassConstraintComponent,
    ),
    ("repaired-target", ROOT / "examples" / "shared" / "ontology" / "fixtures" / "repaired-target.ttl", True, None, None),
)


def main() -> None:
    summary = {}
    for name, fixture, expected_conforms, expected_focus, expected_component in CASES:
        data = Graph().parse(ROOT / "examples" / "shared" / "ontology" / "data.ttl", format="turtle")
        if fixture is not None:
            data.parse(fixture, format="turtle")
        conforms, report, _ = validate(
            data,
            shacl_graph=Graph().parse(ROOT / "examples" / "shared" / "ontology" / "shapes.ttl", format="turtle"),
            inference="none",
            advanced=False,
            abort_on_first=False,
        )
        results = list(report.subjects(RDF.type, SH.ValidationResult))
        if conforms is not expected_conforms:
            raise SystemExit(f"Unexpected conformance for {name}: {conforms}")
        if expected_conforms:
            if results:
                raise SystemExit(f"Unexpected validation results for {name}")
        else:
            if len(results) != 1:
                raise SystemExit(f"Expected one violation for {name}, got {len(results)}")
            result = results[0]
            if (result, SH.focusNode, expected_focus) not in report:
                raise SystemExit(f"Unexpected focus node for {name}")
            if (result, SH.resultPath, OB.targetsAsset) not in report:
                raise SystemExit(f"Unexpected result path for {name}")
            if (result, SH.sourceConstraintComponent, expected_component) not in report:
                raise SystemExit(f"Unexpected constraint component for {name}")
        summary[name] = {
            "conforms": conforms,
            "violations": len(results),
            "focus": str(expected_focus).removeprefix(str(OB)) if expected_focus else None,
        }
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
