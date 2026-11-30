"""Show why a one-axiom range change need not remove a type entailment."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from owlrl import DeductiveClosure, OWLRL_Semantics
from rdflib import Graph, Namespace, RDF, RDFS


HERE = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[3]
ONTOLOGY = ROOT / "examples" / "shared" / "ontology"
OB = Namespace("https://example.org/ontology-book/")


def inference(change_target_range: bool, change_inverse_domain: bool) -> dict:
    graph = Graph().parse(ONTOLOGY / "ontology.ttl", format="turtle")
    if change_target_range:
        graph.remove((OB.targetsAsset, RDFS.range, OB.Equipment))
        graph.add((OB.targetsAsset, RDFS.range, OB.Asset))
    if change_inverse_domain:
        graph.remove((OB.hasWorkOrder, RDFS.domain, OB.Equipment))
        graph.add((OB.hasWorkOrder, RDFS.domain, OB.Asset))
    graph.parse(ONTOLOGY / "data.ttl", format="turtle")
    graph.parse(ONTOLOGY / "fixtures" / "wrong-target-type.ttl", format="turtle")
    DeductiveClosure(OWLRL_Semantics).expand(graph)
    return {
        "CMP-17_as_Equipment": (OB["CMP-17"], RDF.type, OB.Equipment) in graph,
        "CMP-17_as_Asset": (OB["CMP-17"], RDF.type, OB.Asset) in graph,
    }


def report() -> dict:
    return {
        "baseline": inference(False, False),
        "only_targetsAsset_range_widened": inference(True, False),
        "both_range_and_inverse_domain_widened": inference(True, True),
        "note": "In-memory counterfactual; no ontology file is changed and SHACL is separate",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare with saved result")
    args = parser.parse_args()
    result = report()
    if args.check:
        saved = json.loads((HERE / "change-impact-results.json").read_text(encoding="utf-8"))
        if saved != result:
            raise SystemExit("Change impact differs from the saved result")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
