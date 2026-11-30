"""Map the book's synthetic JSON records into a small RDF instance graph.

The mapping is a documented design choice. It does not prove the source records
are true, and it does not run OWL inference or SHACL validation.
"""

from __future__ import annotations

import argparse
import json
from datetime import date
from pathlib import Path

from rdflib import Graph, Literal, Namespace, RDF, RDFS, XSD


HERE = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[3]
CASE_DATA = ROOT / "examples" / "shared" / "case" / "records.json"
OUTPUT = ROOT / "examples" / "shared" / "ontology" / "data.ttl"
OB = Namespace("https://example.org/ontology-book/")


def date_literal(value: str) -> Literal:
    return Literal(date.fromisoformat(value).isoformat(), datatype=XSD.date)


def add_node(graph: Graph, record_id: str, class_iri, label: str) -> None:
    node = OB[record_id]
    graph.add((node, RDF.type, class_iri))
    graph.add((node, OB.recordId, Literal(record_id)))
    graph.add((node, RDFS.label, Literal(label, lang="zh")))


def build_graph(records: dict) -> Graph:
    if records.get("synthetic") is not True:
        raise ValueError("Only the public synthetic case may be mapped by this teaching script")

    graph = Graph()
    graph.bind("ob", OB)
    graph.bind("rdf", RDF)
    graph.bind("rdfs", RDFS)
    graph.bind("xsd", XSD)

    id_sets = {
        "projects": {item["id"] for item in records["projects"]},
        "assets": {item["id"] for item in records["assets"]},
        "components": {item["id"] for item in records["components"]},
        "people": {item["id"] for item in records["people"]},
        "work_orders": {item["id"] for item in records["work_orders"]},
        "events": {item["id"] for item in records["events"]},
    }
    document_ids = {item["document_id"] for item in records["document_revisions"]}
    revision_ids = {item["id"] for item in records["document_revisions"]}
    all_ids = set().union(*id_sets.values(), document_ids, revision_ids)
    expected_count = sum(map(len, id_sets.values())) + len(document_ids) + len(revision_ids)
    if len(all_ids) != expected_count:
        raise ValueError("Record IDs must be unique across case entity types")

    def require(kind: str, record_id: str) -> None:
        if record_id not in id_sets[kind]:
            raise ValueError(f"Unknown {kind} reference: {record_id}")

    for project in records["projects"]:
        add_node(graph, project["id"], OB.Project, project["name"])

    for asset in records["assets"]:
        require("projects", asset["project_id"])
        add_node(graph, asset["id"], OB.Equipment, asset["name"])
        graph.add((OB[asset["id"]], OB.inProject, OB[asset["project_id"]]))

    for component in records["components"]:
        require("assets", component["asset_id"])
        add_node(graph, component["id"], OB.Component, component["name"])
        graph.add((OB[component["id"]], OB.installedOn, OB[component["asset_id"]]))

    for person in records["people"]:
        add_node(graph, person["id"], OB.Person, person["name"])

    document_titles: dict[str, str] = {}
    for revision in records["document_revisions"]:
        document_id = revision["document_id"]
        document_titles.setdefault(document_id, revision["title"])
        if document_titles[document_id] != revision["title"]:
            raise ValueError(f"Conflicting document titles for {document_id}")
    for document_id, title in document_titles.items():
        add_node(graph, document_id, OB.Procedure, title)

    for revision in records["document_revisions"]:
        require("assets", revision["applies_to_asset_id"])
        revision_id = revision["id"]
        subject = OB[revision_id]
        add_node(graph, revision_id, OB.ProcedureRevision, f"{revision['title']} {revision_id}")
        graph.add((subject, OB.revisionOf, OB[revision["document_id"]]))
        graph.add((subject, OB.appliesToAsset, OB[revision["applies_to_asset_id"]]))
        graph.add((subject, OB.status, Literal(revision["status"])))
        if revision["status"] == "approved":
            graph.add((subject, RDF.type, OB.ApprovedRevision))
        for field, predicate in (
            ("approved_at", OB.approvedAt),
            ("effective_from", OB.effectiveFrom),
            ("effective_until", OB.effectiveUntil),
        ):
            if revision[field] is not None:
                graph.add((subject, predicate, date_literal(revision[field])))

    for order in records["work_orders"]:
        require("assets", order["asset_id"])
        require("people", order["assignee_id"])
        subject = OB[order["id"]]
        add_node(graph, order["id"], OB.WorkOrder, order["id"])
        graph.add((subject, OB.targetsAsset, OB[order["asset_id"]]))
        graph.add((subject, OB.assignedTo, OB[order["assignee_id"]]))
        graph.add((subject, OB.status, Literal(order["status"])))

    for event in records["events"]:
        require("assets", event["asset_id"])
        require("components", event["component_id"])
        if event["type"] != "component_replacement":
            raise ValueError(f"Unsupported teaching event type: {event['type']}")
        subject = OB[event["id"]]
        add_node(graph, event["id"], OB.ComponentReplacement, event["id"])
        graph.add((subject, OB.affectsAsset, OB[event["asset_id"]]))
        graph.add((subject, OB.involvesComponent, OB[event["component_id"]]))
        graph.add((subject, OB.occurredOn, date_literal(event["occurred_on"])))

    return graph


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare data.ttl with current JSON mapping")
    args = parser.parse_args()
    records = json.loads(CASE_DATA.read_text(encoding="utf-8"))
    graph = build_graph(records)
    if args.check:
        saved = Graph().parse(OUTPUT, format="turtle")
        if set(saved) != set(graph):
            raise SystemExit("data.ttl differs from records.json mapping; rerun build_graph.py")
        print(f"RDF mapping matches JSON: {len(graph)} triples")
    else:
        OUTPUT.write_text(graph.serialize(format="turtle").rstrip() + "\n", encoding="utf-8")
        print(f"Wrote {OUTPUT.name}: {len(graph)} triples")


if __name__ == "__main__":
    main()
