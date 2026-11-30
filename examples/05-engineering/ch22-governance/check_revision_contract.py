"""Compare class-targeted SHACL with an explicit revision mapping contract."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from pyshacl import validate
from rdflib import Graph, Literal, Namespace, RDF, XSD


HERE = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[3]
ONTOLOGY = ROOT / "examples" / "shared" / "ontology"
QUERIES = ROOT / "examples" / "03-formalization" / "ch13-sparql" / "queries"
SAVED = HERE / "revision-contract-results.json"
OB = Namespace("https://example.org/ontology-book/")
SH = Namespace("http://www.w3.org/ns/shacl#")
R2 = OB["PROC-07@r2"]
R3 = OB["PROC-07@r3"]


def clone(source: Graph) -> Graph:
    graph = Graph()
    for triple in source:
        graph.add(triple)
    return graph


def mapping_issues(data: Graph) -> list[dict[str, str]]:
    """Check only the status/type/date agreement defined for this teaching case."""
    issues: list[dict[str, str]] = []
    revisions = set(data.subjects(OB.revisionOf, None))
    for revision in sorted(revisions, key=str):
        record_id = str(revision).removeprefix(str(OB))
        statuses = list(data.objects(revision, OB.status))
        if len(statuses) != 1 or str(statuses[0]) not in {"approved", "draft"}:
            issues.append({"revision": record_id, "code": "status_missing_or_out_of_scope"})
            continue
        status = str(statuses[0])
        if (revision, RDF.type, OB.ProcedureRevision) not in data:
            issues.append({"revision": record_id, "code": "revision_type_missing"})
        typed_approved = (revision, RDF.type, OB.ApprovedRevision) in data
        if status == "approved" and not typed_approved:
            issues.append({"revision": record_id, "code": "approved_type_missing"})
        if status != "approved" and typed_approved:
            issues.append({"revision": record_id, "code": "nonapproved_has_approved_type"})
        if status == "approved":
            starts = list(data.objects(revision, OB.effectiveFrom))
            if len(starts) != 1 or starts[0].datatype != XSD.date:
                issues.append({"revision": record_id, "code": "effective_from_missing_or_invalid"})
    return issues


def assess(data: Graph, shapes: Graph) -> dict:
    conforms, report, _ = validate(
        data,
        shacl_graph=shapes,
        inference="none",
        advanced=False,
        abort_on_first=False,
    )
    results = list(report.subjects(RDF.type, SH.ValidationResult))
    details = sorted(
        (
            {
                "focus": str(next(report.objects(result, SH.focusNode))).removeprefix(str(OB)),
                "path": str(next(report.objects(result, SH.resultPath))).removeprefix(str(OB)),
            }
            for result in results
        ),
        key=lambda item: (item["focus"], item["path"]),
    )
    return {
        "current_shacl_conforms": conforms,
        "current_shacl_violations": len(results),
        "current_shacl_results": details,
        "cq02_answer": [
            str(row.id)
            for row in data.query((QUERIES / "cq02.rq").read_text(encoding="utf-8"))
        ],
        "mapping_contract_issues": mapping_issues(data),
    }


def check() -> dict:
    base = Graph().parse(ONTOLOGY / "data.ttl", format="turtle")
    shapes = Graph().parse(ONTOLOGY / "shapes.ttl", format="turtle")
    approved_type = (R2, RDF.type, OB.ApprovedRevision)
    start = (R2, OB.effectiveFrom, Literal("2026-03-01", datatype=XSD.date))
    if approved_type not in base or start not in base:
        raise AssertionError("The baseline approved revision changed")

    missing_type_only = clone(base)
    missing_type_only.remove(approved_type)

    missing_type_and_date = clone(base)
    missing_type_and_date.remove(approved_type)
    missing_type_and_date.remove(start)

    draft_misclassified = clone(base)
    draft_misclassified.add((R3, RDF.type, OB.ApprovedRevision))
    draft_misclassified.add((R3, OB.effectiveFrom, Literal("2026-03-10", datatype=XSD.date)))

    missing_date_only = clone(base)
    missing_date_only.remove(start)

    cases = {
        "baseline": assess(base, shapes),
        "approved_missing_type_only": assess(missing_type_only, shapes),
        "approved_missing_type_and_date": assess(missing_type_and_date, shapes),
        "draft_misclassified_with_date": assess(draft_misclassified, shapes),
        "approved_missing_date_only": assess(missing_date_only, shapes),
    }
    expected = {
        "baseline": (True, 0, [], ["PROC-07@r2"], []),
        "approved_missing_type_only": (
            True,
            0,
            [],
            ["PROC-07@r2"],
            ["approved_type_missing"],
        ),
        "approved_missing_type_and_date": (
            True,
            0,
            [],
            [],
            ["approved_type_missing", "effective_from_missing_or_invalid"],
        ),
        "draft_misclassified_with_date": (
            True,
            0,
            [],
            ["PROC-07@r2"],
            ["nonapproved_has_approved_type"],
        ),
        "approved_missing_date_only": (
            False,
            1,
            [{"focus": "PROC-07@r2", "path": "effectiveFrom"}],
            [],
            ["effective_from_missing_or_invalid"],
        ),
    }
    for name, (conforms, violations, shacl_results, cq02_answer, issue_codes) in expected.items():
        actual = cases[name]
        if (
            actual["current_shacl_conforms"] is not conforms
            or actual["current_shacl_violations"] != violations
            or actual["current_shacl_results"] != shacl_results
            or actual["cq02_answer"] != cq02_answer
            or [item["code"] for item in actual["mapping_contract_issues"]] != issue_codes
        ):
            raise AssertionError(f"Unexpected revision-contract counterexample: {name}")

    return {
        "synthetic": True,
        "changed_repository_data": False,
        "cases": cases,
        "boundary": "额外检查只对带 revisionOf 的教学记录执行状态、显式类型和日期映射约定；若连 revisionOf 都漏掉，须由源记录与图的全量映射对照发现。它不核定真实审批、来源、所有合法状态或版本唯一性。",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare with saved result")
    parser.add_argument("--write", action="store_true", help="update saved result")
    args = parser.parse_args()
    if args.check and args.write:
        parser.error("--check and --write are mutually exclusive")
    result = check()
    if args.check and result != json.loads(SAVED.read_text(encoding="utf-8")):
        raise SystemExit("Revision-contract counterexample differs from saved result")
    output = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.write:
        temporary = SAVED.with_suffix(".json.tmp")
        temporary.write_text(output, encoding="utf-8")
        temporary.replace(SAVED)
    print(output, end="")


if __name__ == "__main__":
    main()
