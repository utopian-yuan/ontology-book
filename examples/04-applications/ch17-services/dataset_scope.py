"""Show why a query must name the reviewed snapshot it means to read.

The RDF Dataset is an in-memory teaching fixture. Named graphs organize
historical, current, and provenance records; they do not grant access rights.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from pyshacl import validate
from rdflib import Dataset, Graph, Namespace, RDF, URIRef


ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
INGEST = ROOT / "examples" / "04-applications" / "ch16-ingest"
OUTPUT = HERE / "dataset-scope-results.json"
SHAPES = HERE / "validation-scope-shapes.ttl"
OB = Namespace("https://example.org/ontology-book/")
SH = Namespace("http://www.w3.org/ns/shacl#")
EARLY = URIRef("https://example.org/ontology-book/graph/accepted-early")
CURRENT = URIRef("https://example.org/ontology-book/graph/accepted-current")
PROVENANCE = URIRef("https://example.org/ontology-book/graph/provenance")

sys.path.insert(0, str(INGEST))
from prov_projection import check_projection, project  # noqa: E402
from verify_ingest import approved_claims, claim_graph, parse_time, read_fixture, verify_sources  # noqa: E402


def local_id(value: URIRef) -> str:
    if not str(value).startswith(str(OB)):
        raise ValueError(f"Unexpected example IRI: {value}")
    return str(value)[len(str(OB)):]


def build_dataset() -> Dataset:
    sources, claims = read_fixture()
    verify_sources(sources, claims)
    snapshots = json.loads((INGEST / "expected-snapshots.json").read_text(encoding="utf-8"))
    dataset = Dataset(default_union=False)

    early_claims = approved_claims(claims, parse_time(snapshots["early"]["as_of"]))
    if sorted(claim["id"] for claim in early_claims) != snapshots["early"]["accepted_claim_ids"]:
        raise AssertionError("Early review snapshot changed")
    early_graph = dataset.graph(EARLY)
    early_graph += claim_graph(early_claims)

    current_claims = approved_claims(claims, parse_time(snapshots["current"]["as_of"]))
    if sorted(claim["id"] for claim in current_claims) != snapshots["current"]["accepted_claim_ids"]:
        raise AssertionError("Current review snapshot changed")
    reviewed_current = claim_graph(current_claims)
    saved_current = Graph().parse(INGEST / "accepted-facts.ttl", format="turtle")
    if set(reviewed_current) != set(saved_current):
        raise AssertionError("Saved current facts differ from the review ledger")
    current_graph = dataset.graph(CURRENT)
    current_graph += saved_current

    saved_provenance = Graph().parse(INGEST / "provenance.ttl", format="turtle")
    expected_provenance = project(sources, claims)
    check_projection(expected_provenance, claims)
    if set(saved_provenance) != set(expected_provenance):
        raise AssertionError("Saved provenance differs from the verified review ledger")
    provenance_graph = dataset.graph(PROVENANCE)
    provenance_graph += saved_provenance
    if len(dataset.default_graph) != 0:
        raise AssertionError("The default graph must stay empty in this example")
    if len(set(dataset.graphs())) != 4:
        raise AssertionError("Expected three named graphs and one empty default graph")
    return dataset


def validation_scope(graph: Graph, shapes: Graph) -> dict:
    conforms, report, _ = validate(
        graph,
        shacl_graph=shapes,
        inference="none",
        advanced=False,
        abort_on_first=False,
    )
    focus_nodes = sorted({local_id(subject) for subject in graph.subjects(OB.targetsAsset, None)})
    results = list(report.subjects(RDF.type, SH.ValidationResult))
    return {
        "conforms": bool(conforms),
        "focus_nodes": focus_nodes,
        "violation_count": len(results),
    }


def report() -> dict:
    dataset = build_dataset()
    current_query = f"""
        PREFIX ob: <{OB}>
        SELECT ?asset WHERE {{
          GRAPH <{CURRENT}> {{ ob:WO-04 ob:targetsAsset ?asset . }}
        }}
    """
    any_graph_query = f"""
        PREFIX ob: <{OB}>
        SELECT ?graph ?asset WHERE {{
          GRAPH ?graph {{ ob:WO-04 ob:targetsAsset ?asset . }}
        }}
    """
    default_graph_query = f"""
        PREFIX ob: <{OB}>
        SELECT ?asset WHERE {{ ob:WO-04 ob:targetsAsset ?asset . }}
    """
    current_targets = sorted(local_id(row.asset) for row in dataset.query(current_query))
    default_targets = sorted(local_id(row.asset) for row in dataset.query(default_graph_query))
    all_matches = sorted(
        (
            {"graph": local_id(row.graph), "asset": local_id(row.asset)}
            for row in dataset.query(any_graph_query)
        ),
        key=lambda item: (item["graph"], item["asset"]),
    )
    expected_all = [
        {"graph": local_id(CURRENT), "asset": "EQ-17"},
        {"graph": local_id(EARLY), "asset": "EQ-18"},
    ]
    if default_targets or current_targets != ["EQ-17"] or all_matches != expected_all:
        raise AssertionError("Snapshot-scoped and all-graph queries differ from the expected case")

    provenance = dataset.graph(PROVENANCE)
    old_claim = OB["claim/CL-001"]
    if not {
        (old_claim, RDF.subject, OB["WO-04"]),
        (old_claim, RDF.predicate, OB.targetsAsset),
        (old_claim, RDF.object, OB["EQ-18"]),
    }.issubset(set(provenance)):
        raise AssertionError("The old candidate is missing from the provenance graph")
    if (OB["WO-04"], OB.targetsAsset, OB["EQ-18"]) in provenance:
        raise AssertionError("A reified candidate became a business fact in the provenance graph")
    if (OB["WO-04"], OB.targetsAsset, OB["EQ-18"]) in dataset.graph(CURRENT):
        raise AssertionError("The old target leaked into the current graph")

    shapes = Graph().parse(SHAPES, format="turtle")
    union_graph = Graph()
    for named_graph in (dataset.graph(EARLY), dataset.graph(CURRENT), dataset.graph(PROVENANCE)):
        union_graph += named_graph
    validation_scopes = {
        "empty_default": validation_scope(dataset.default_graph, shapes),
        "accepted_current": validation_scope(dataset.graph(CURRENT), shapes),
        "all_named_union": validation_scope(union_graph, shapes),
    }
    expected_validation_scopes = {
        "empty_default": {"conforms": True, "focus_nodes": [], "violation_count": 0},
        "accepted_current": {"conforms": True, "focus_nodes": ["WO-04"], "violation_count": 0},
        "all_named_union": {"conforms": False, "focus_nodes": ["WO-04"], "violation_count": 1},
    }
    if validation_scopes != expected_validation_scopes:
        raise AssertionError("SHACL graph-scope results differ from the expected case")

    return {
        "synthetic": True,
        "named_graphs": [local_id(CURRENT), local_id(EARLY), local_id(PROVENANCE)],
        "default_targets": default_targets,
        "current_targets": current_targets,
        "all_graph_matches": all_matches,
        "old_candidate_described_in_provenance": True,
        "old_business_triple_in_provenance": False,
        "validation_scopes": validation_scopes,
        "shacl_server_tested": False,
        "permissions_tested": False,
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
            raise SystemExit("Dataset scope result differs from the saved teaching result")
    elif args.write:
        temporary = OUTPUT.with_suffix(".json.tmp")
        temporary.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        temporary.replace(OUTPUT)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
