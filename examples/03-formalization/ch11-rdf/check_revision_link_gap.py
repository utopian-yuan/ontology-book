"""Show that CQ-02 does not test a revision's parent-document link."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from pyshacl import validate
from rdflib import Graph, Namespace, RDF

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "examples" / "03-formalization" / "ch13-sparql"))
from run_queries import run  # noqa: E402


HERE = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[3]
EXPECTED = ROOT / "examples" / "shared" / "case" / "expected-answers.json"
SAVED = HERE / "revision-link-gap-results.json"
OB = Namespace("https://example.org/ontology-book/")
SH = Namespace("http://www.w3.org/ns/shacl#")
LINK = (OB["PROC-07@r2"], OB.revisionOf, OB["PROC-07"])

CANDIDATE_SHAPE = """
@prefix ob: <https://example.org/ontology-book/> .
@prefix sh: <http://www.w3.org/ns/shacl#> .

ob:RevisionDocumentLinkShape a sh:NodeShape ;
    sh:targetClass ob:ProcedureRevision ;
    sh:property [
        sh:path ob:revisionOf ;
        sh:minCount 1 ;
        sh:class ob:Procedure
    ] .
"""


def clone(source: Graph) -> Graph:
    target = Graph()
    for triple in source:
        target.add(triple)
    return target


def validation(graph: Graph, shapes: Graph) -> dict:
    conforms, report, _ = validate(
        graph,
        shacl_graph=shapes,
        inference="none",
        advanced=False,
        abort_on_first=False,
    )
    results = list(report.subjects(RDF.type, SH.ValidationResult))
    return {
        "conforms": bool(conforms),
        "violations": len(results),
        "focus_nodes": sorted(
            {str(report.value(item, SH.focusNode)).removeprefix(str(OB)) for item in results}
        ),
        "result_paths": sorted(
            {str(report.value(item, SH.resultPath)).removeprefix(str(OB)) for item in results}
        ),
        "constraint_components": sorted(
            {str(report.value(item, SH.sourceConstraintComponent)).removeprefix(str(SH))
             for item in results}
        ),
    }


def check() -> dict:
    original = Graph().parse(ROOT / "examples" / "shared" / "ontology" / "data.ttl", format="turtle")
    if LINK not in original:
        raise AssertionError("The baseline revision-document link is missing")
    altered = clone(original)
    altered.remove(LINK)
    if len(altered) != len(original) - 1:
        raise AssertionError("The counterexample must remove exactly one triple")

    expected = json.loads(EXPECTED.read_text(encoding="utf-8"))
    original_answers = run(original)
    altered_answers = run(altered)
    if original_answers != expected or altered_answers != expected:
        raise AssertionError("The five fixed instance answers should remain unchanged")

    current_shapes = Graph().parse(ROOT / "examples" / "shared" / "ontology" / "shapes.ttl", format="turtle")
    candidate_shape = Graph().parse(data=CANDIDATE_SHAPE, format="turtle")
    current_before = validation(original, current_shapes)
    current_after = validation(altered, current_shapes)
    candidate_before = validation(original, candidate_shape)
    candidate_after = validation(altered, candidate_shape)
    expected_failure = {
        "conforms": False,
        "violations": 1,
        "focus_nodes": ["PROC-07@r2"],
        "result_paths": ["revisionOf"],
        "constraint_components": ["MinCountConstraintComponent"],
    }
    if (
        current_before != current_after
        or current_before["conforms"] is not True
        or candidate_before["conforms"] is not True
        or candidate_after != expected_failure
    ):
        raise AssertionError("Unexpected current or candidate SHACL result")

    return {
        "removed_triple": "PROC-07@r2 revisionOf PROC-07",
        "removed_only_one_triple": True,
        "fixed_instance_questions": {"original": "5/5", "without_link": "5/5"},
        "cq02_answer": {
            "original": original_answers["CQ-02_effective_procedures"],
            "without_link": altered_answers["CQ-02_effective_procedures"],
        },
        "current_shapes": {"original": current_before, "without_link": current_after},
        "candidate_link_shape": {"original": candidate_before, "without_link": candidate_after},
        "boundary": "临时形状只检查给定数据图中修订版至少连一份按类路径属于 Procedure 的规程；不限定最多一份，也不核验文档身份、来源权威、真实批准或跨系统版本沿革。",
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
        raise SystemExit("Revision-link counterexample differs from the saved result")
    output = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.write:
        temporary = SAVED.with_suffix(".json.tmp")
        temporary.write_text(output, encoding="utf-8")
        temporary.replace(SAVED)
    print(output, end="")


if __name__ == "__main__":
    main()
