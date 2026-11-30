"""Contrast an absent relation, a rejected claim, and an explicit OWL 2 negation.

This checks RDF encodings in isolated, synthetic in-memory graphs. It does not
run an OWL 2 consistency reasoner or make a business claim about EQ-18.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from rdflib import BNode, Graph, Namespace, OWL, RDF


HERE = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[3]
SAVED = HERE / "negative-assertion-results.json"
OB = Namespace("https://example.org/ontology-book/")
REVISION = OB["PROC-07@r2"]
OTHER_REVISION = OB["PROC-HYP@r1"]
ASSET = OB["EQ-18"]
RELATION = (REVISION, OB.appliesToAsset, ASSET)


def load_data() -> Graph:
    return Graph().parse(ROOT / "examples" / "shared" / "ontology" / "data.ttl", format="turtle")


def copy_graph(source: Graph) -> Graph:
    graph = Graph()
    for triple in source:
        graph.add(triple)
    return graph


def negative_nodes(graph: Graph) -> list:
    return [
        node
        for node in graph.subjects(RDF.type, OWL.NegativePropertyAssertion)
        if (node, OWL.sourceIndividual, REVISION) in graph
        and (node, OWL.assertionProperty, OB.appliesToAsset) in graph
        and (node, OWL.targetIndividual, ASSET) in graph
    ]


def add_negative(graph: Graph) -> None:
    node = BNode()
    graph.add((node, RDF.type, OWL.NegativePropertyAssertion))
    graph.add((node, OWL.sourceIndividual, REVISION))
    graph.add((node, OWL.assertionProperty, OB.appliesToAsset))
    graph.add((node, OWL.targetIndividual, ASSET))


def snapshot(graph: Graph) -> dict:
    return {
        "direct_positive_subjects_for_EQ-18": sorted(
            str(subject).removeprefix(str(OB))
            for subject in graph.subjects(OB.appliesToAsset, ASSET)
        ),
        "r2_to_EQ-18_positive_triple": RELATION in graph,
        "r2_to_EQ-18_negative_assertions": len(negative_nodes(graph)),
        "other_revision_explicitly_different_from_r2": (
            OTHER_REVISION, OWL.differentFrom, REVISION
        ) in graph,
    }


def rejected_candidate() -> dict:
    graph = Graph().parse(ROOT / "examples" / "04-applications" / "ch16-ingest" / "provenance.ttl", format="turtle")
    claim = OB["claim/CL-004"]
    review = OB["review/CL-004-1"]
    published = OB["published/CL-004"]
    if not all(
        triple in graph
        for triple in (
            (claim, RDF.type, RDF.Statement),
            (claim, RDF.subject, REVISION),
            (claim, RDF.predicate, OB.appliesToAsset),
            (claim, RDF.object, ASSET),
        )
    ):
        raise ValueError("CL-004 is no longer the expected reified candidate")
    if str(graph.value(review, OB.reviewState)) != "rejected":
        raise ValueError("CL-004 is no longer rejected")
    if RELATION in graph or any(graph.triples((published, None, None))) or negative_nodes(graph):
        raise ValueError("CL-004's local provenance now contains a positive, publication, or negation")
    return {
        "claim": "CL-004",
        "review_state": "rejected",
        "reified_candidate_present": True,
        "direct_positive_in_local_provenance": False,
        "published_entity_in_local_provenance": False,
        "explicit_negative_in_local_provenance": False,
    }


def report() -> dict:
    ontology = Graph().parse(ROOT / "examples" / "shared" / "ontology" / "ontology.ttl", format="turtle")
    if (OB.appliesToAsset, RDF.type, OWL.ObjectProperty) not in ontology:
        raise ValueError("appliesToAsset is no longer declared as an object property")
    base = load_data()
    negative = copy_graph(base)
    add_negative(negative)
    other = copy_graph(negative)
    other.add((OTHER_REVISION, OWL.differentFrom, REVISION))
    other.add((OTHER_REVISION, OB.appliesToAsset, ASSET))
    same = copy_graph(negative)
    same.add(RELATION)

    cases = {
        "main_snapshot": snapshot(base),
        "hypothetical_negative": snapshot(negative),
        "different_revision_positive": snapshot(other),
        "same_pair_positive_and_negative": snapshot(same),
    }
    if [case["direct_positive_subjects_for_EQ-18"] for case in cases.values()] != [
        [], [], ["PROC-HYP@r1"], ["PROC-07@r2"]
    ]:
        raise ValueError("Direct-positive contrast differs")
    if [case["r2_to_EQ-18_negative_assertions"] for case in cases.values()] != [0, 1, 1, 1]:
        raise ValueError("Explicit-negative contrast differs")
    if [case["other_revision_explicitly_different_from_r2"] for case in cases.values()] != [
        False, False, True, False
    ]:
        raise ValueError("The distinct-revision hypothesis differs")
    if RELATION in base or any(base.subjects(RDF.type, OWL.NegativePropertyAssertion)):
        raise ValueError("The main data graph gained an applicability assertion or negation")

    return {
        "synthetic": True,
        "main_data_changed": False,
        "owl_consistency_reasoner_called": False,
        "rejected_candidate": rejected_candidate(),
        "cases": cases,
        "boundary": "The script only checks explicit RDF triples in separate local graphs. OWL 2 Direct Semantics makes the positive and negative assertions for exactly the same property-individual pair incompatible, but this script does not prove consistency or real-world non-applicability. The hypothetical differentFrom and other revision are not reviewed business facts.",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare with the saved teaching result")
    parser.add_argument("--write", action="store_true", help="save the verified teaching result")
    args = parser.parse_args()
    if args.check and args.write:
        parser.error("--check and --write are mutually exclusive")

    result = report()
    if args.check and result != json.loads(SAVED.read_text(encoding="utf-8")):
        raise SystemExit("Negative-assertion contrast differs from the saved result")
    output = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.write:
        temporary = SAVED.with_suffix(".json.tmp")
        temporary.write_text(output, encoding="utf-8")
        temporary.replace(SAVED)
    print(output, end="")


if __name__ == "__main__":
    main()
