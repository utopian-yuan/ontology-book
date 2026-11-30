"""Contrast fixed instance answers with one missing model-level entailment."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from owlrl import DeductiveClosure, OWLRL_Semantics
from rdflib import Graph, Namespace, RDF, RDFS

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "examples" / "03-formalization" / "ch13-sparql"))
from run_queries import run  # noqa: E402


HERE = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[3]
EXPECTED = ROOT / "examples" / "shared" / "case" / "expected-answers.json"
SAVED = HERE / "cq-model-gap-results.json"
OB = Namespace("https://example.org/ontology-book/")
AXIOM = (OB.Equipment, RDFS.subClassOf, OB.Asset)
ASSET_TYPE = (OB["EQ-17"], RDF.type, OB.Asset)


def clone(source: Graph) -> Graph:
    result = Graph()
    for triple in source:
        result.add(triple)
    return result


def entails_asset_type(source: Graph) -> bool:
    if ASSET_TYPE in source:
        raise AssertionError("The Asset type must not be explicit in this example")
    graph = clone(source)
    DeductiveClosure(OWLRL_Semantics).expand(graph)
    return ASSET_TYPE in graph


def check() -> dict:
    baseline = Graph().parse(ROOT / "examples" / "shared" / "ontology" / "ontology.ttl", format="turtle")
    baseline.parse(ROOT / "examples" / "shared" / "ontology" / "data.ttl", format="turtle")
    if AXIOM not in baseline:
        raise AssertionError("The teaching ontology has lost its Equipment subclass axiom")

    altered = clone(baseline)
    altered.remove(AXIOM)
    if len(altered) != len(baseline) - 1:
        raise AssertionError("The counterexample must remove exactly one triple")

    expected = json.loads(EXPECTED.read_text(encoding="utf-8"))
    baseline_answers = run(baseline)
    altered_answers = run(altered)
    if baseline_answers != expected or altered_answers != expected:
        raise AssertionError("All five fixed instance answers must remain correct")

    baseline_entails = entails_asset_type(baseline)
    altered_entails = entails_asset_type(altered)
    if not baseline_entails or altered_entails:
        raise AssertionError("The selected model-level entailment must disappear")

    return {
        "removed_axiom": "Equipment rdfs:subClassOf Asset",
        "removed_only_one_triple": True,
        "baseline_instance_questions": "5/5",
        "altered_instance_questions": "5/5",
        "EQ-17_is_Asset_after_owlrl": {
            "baseline": baseline_entails,
            "altered": altered_entails,
        },
        "boundary": "五道实例问句在固定合成数据上的答案不检验这条类层级公理；资产上位类是否适合真实业务仍须领域审定。",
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
        raise SystemExit("CQ/model counterexample differs from the saved result")
    output = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.write:
        temporary = SAVED.with_suffix(".json.tmp")
        temporary.write_text(output, encoding="utf-8")
        temporary.replace(SAVED)
    print(output, end="")


if __name__ == "__main__":
    main()
