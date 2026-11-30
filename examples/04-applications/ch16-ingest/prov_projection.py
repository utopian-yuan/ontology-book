"""Project the synthetic claim ledger with selected PROV-O terms.

The projection records candidates and review history. It never asserts a
candidate's subject-predicate-object triple in the provenance graph.
"""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote

from rdflib import Graph, Literal, Namespace, RDF, RDFS, XSD

from verify_ingest import approved_claims, claim_graph, parse_time, read_fixture, state_as_of, verify_sources


HERE = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[3]
OUTPUT = HERE / "provenance.ttl"
PUBLISHED_FACTS = HERE / "accepted-facts.ttl"
SNAPSHOTS = HERE / "expected-snapshots.json"
OB = Namespace("https://example.org/ontology-book/")
PROV = Namespace("http://www.w3.org/ns/prov#")


def iri(kind: str, identifier: str):
    return OB[f"{kind}/{quote(identifier, safe='-._~')}"]


def fragment_id(claim: dict) -> str:
    locator = claim["locator"]
    if ("row" in locator) == ("line" in locator):
        raise ValueError(f"Claim needs exactly one source row or line: {claim['id']}")
    key = "row" if "row" in locator else "line"
    return f"{claim['source_version']}-{key}-{locator[key]}"


def project(sources: list[dict], claims: list[dict]) -> Graph:
    graph = Graph()
    graph.bind("ob", OB)
    graph.bind("prov", PROV)
    graph.bind("rdf", RDF)
    graph.bind("xsd", XSD)

    for source in sources:
        source_node = iri("source", source["id"])
        graph.add((source_node, RDF.type, PROV.Entity))
        graph.add((source_node, OB.fileName, Literal(source["file"])))
        graph.add((source_node, OB.sha256, Literal(source["sha256"])))

    for claim in claims:
        # Validate the complete decision sequence, including entries after the
        # current teaching snapshot.
        state_as_of(claim, datetime.max.replace(tzinfo=timezone.utc))
        subject, predicate, obj = next(iter(claim_graph([claim])))
        claim_node = iri("claim", claim["id"])
        source_node = iri("source", claim["source_version"])
        fragment_node = iri("fragment", fragment_id(claim))
        locator = claim["locator"]

        graph.add((fragment_node, RDF.type, PROV.Entity))
        graph.add((fragment_node, PROV.wasDerivedFrom, source_node))
        if "row" in locator:
            graph.add((fragment_node, OB.rowNumber, Literal(locator["row"], datatype=XSD.integer)))
        else:
            graph.add((fragment_node, OB.lineNumber, Literal(locator["line"], datatype=XSD.integer)))
            graph.add((fragment_node, OB.sourceQuote, Literal(locator["quote"])))

        # RDF 1.1 reification describes a candidate triple token. These four
        # metadata triples do not assert the described business triple.
        graph.add((claim_node, RDF.type, RDF.Statement))
        graph.add((claim_node, RDF.type, PROV.Entity))
        graph.add((claim_node, RDF.subject, subject))
        graph.add((claim_node, RDF.predicate, predicate))
        graph.add((claim_node, RDF.object, obj))
        graph.add((claim_node, PROV.wasDerivedFrom, fragment_node))

        published_node = iri("published", claim["id"])
        for index, decision in enumerate(claim["decisions"], start=1):
            review_node = iri("review", f"{claim['id']}-{index}")
            reviewer_node = iri("reviewer", decision["reviewer"])
            graph.add((reviewer_node, RDF.type, PROV.Agent))
            graph.add((reviewer_node, RDFS.label, Literal(decision["reviewer"], lang="zh")))
            graph.add((review_node, RDF.type, PROV.Activity))
            graph.add((review_node, PROV.used, claim_node))
            graph.add((review_node, PROV.used, fragment_node))
            graph.add((review_node, PROV.wasAssociatedWith, reviewer_node))
            graph.add((review_node, PROV.endedAtTime, Literal(parse_time(decision["at"]))))
            graph.add((review_node, OB.reviewState, Literal(decision["state"])))
            graph.add((review_node, OB.reviewReason, Literal(decision["reason"], lang="zh")))
            if decision["state"] == "approved":
                graph.add((published_node, RDF.type, PROV.Entity))
                graph.add((published_node, PROV.wasDerivedFrom, claim_node))
                graph.add((published_node, PROV.wasGeneratedBy, review_node))
            elif decision["state"] == "retracted":
                graph.add((published_node, PROV.wasInvalidatedBy, review_node))
    return graph


def check_projection(graph: Graph, claims: list[dict]) -> dict:
    all_candidate_triples = set(claim_graph(claims))
    if all_candidate_triples & set(graph):
        raise AssertionError("A candidate business triple leaked into the provenance graph")

    snapshots = json.loads(SNAPSHOTS.read_text(encoding="utf-8"))
    current_fixture = snapshots["current"]
    current_approved = approved_claims(claims, parse_time(current_fixture["as_of"]))
    current_ids = {claim["id"] for claim in current_approved}
    if current_ids != set(current_fixture["accepted_claim_ids"]):
        raise AssertionError("Current review snapshot changed")
    current_triples = set(claim_graph(current_approved))
    if current_triples != set(Graph().parse(PUBLISHED_FACTS, format="turtle")):
        raise AssertionError("Current domain facts and the review ledger differ")

    published_ids = {
        claim["id"]
        for claim in claims
        if (iri("published", claim["id"]), RDF.type, PROV.Entity) in graph
    }
    active_ids = {
        claim_id for claim_id in published_ids
        if not any(graph.objects(iri("published", claim_id), PROV.wasInvalidatedBy))
    }
    if active_ids != current_ids or len(published_ids) != 10:
        raise AssertionError("Publication and retraction do not match the complete local ledger")
    old = iri("published", "CL-001")
    if (old, PROV.wasInvalidatedBy, iri("review", "CL-001-2")) not in graph:
        raise AssertionError("The old erroneous publication lacks its retraction activity")
    if iri("published", "CL-004") in set(graph.subjects(RDF.type, PROV.Entity)):
        raise AssertionError("The rejected claim was published")
    if (iri("claim", "CL-004"), RDF.type, RDF.Statement) not in graph:
        raise AssertionError("The rejected candidate was lost from the audit projection")

    counts = {
        "source_versions": len(set(graph.subjects(OB.sha256, None))),
        "source_fragments": len(set(graph.subjects(OB.rowNumber, None)) | set(graph.subjects(OB.lineNumber, None))),
        "candidate_statements": len(set(graph.subjects(RDF.type, RDF.Statement))),
        "review_activities": len(set(graph.subjects(RDF.type, PROV.Activity))),
        "reviewer_agents": len(set(graph.subjects(RDF.type, PROV.Agent))),
        "historically_published": len(published_ids),
        "currently_published": len(active_ids),
        "retracted_publications": len(set(graph.subjects(PROV.wasInvalidatedBy, None))),
        "unasserted_candidate_triples": len(all_candidate_triples),
    }
    if counts != {
        "source_versions": 4,
        "source_fragments": 10,
        "candidate_statements": 11,
        "review_activities": 12,
        "reviewer_agents": 3,
        "historically_published": 10,
        "currently_published": 9,
        "retracted_publications": 1,
        "unasserted_candidate_triples": 11,
    }:
        raise AssertionError(f"Unexpected projection counts: {counts}")
    return counts


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare with the saved provenance graph")
    parser.add_argument("--write", action="store_true", help="write the reviewed provenance graph")
    args = parser.parse_args()
    if args.check and args.write:
        parser.error("--check and --write are mutually exclusive")
    sources, claims = read_fixture()
    verify_sources(sources, claims)
    graph = project(sources, claims)
    counts = check_projection(graph, claims)
    if args.check:
        saved = Graph().parse(OUTPUT, format="turtle")
        if set(saved) != set(graph):
            raise SystemExit("provenance.ttl differs from the verified ledger projection")
    elif args.write:
        temporary = OUTPUT.with_suffix(".ttl.tmp")
        temporary.write_text(graph.serialize(format="turtle").rstrip() + "\n", encoding="utf-8")
        temporary.replace(OUTPUT)
    print(json.dumps(counts, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
