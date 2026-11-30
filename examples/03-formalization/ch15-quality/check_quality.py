"""Check machine-readable term documentation coverage in the teaching ontology."""

from __future__ import annotations

import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path

from rdflib import Graph, OWL, RDF, RDFS, SKOS, URIRef


HERE = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[3]
ONTOLOGY = ROOT / "examples" / "shared" / "ontology" / "ontology.ttl"
CHECKER = Path(__file__).resolve()
SAVED = HERE / "quality-results.json"
TERM_TYPES = (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty)
TERM_NAMESPACE = "https://example.org/ontology-book/"


def declared_terms(graph: Graph) -> set[URIRef]:
    return {
        subject
        for category in TERM_TYPES
        for subject in graph.subjects(RDF.type, category)
        if isinstance(subject, URIRef) and str(subject).startswith(TERM_NAMESPACE)
    }


def local_references(graph: Graph) -> set[URIRef]:
    references = {
        node
        for triple in graph
        for node in triple
        if isinstance(node, URIRef) and str(node).startswith(TERM_NAMESPACE)
    }
    references.discard(URIRef(TERM_NAMESPACE))  # ontology IRI, not a class or property
    return references


def range_typo_probe(graph: Graph, terms: set[URIRef]) -> dict:
    property_iri = URIRef(TERM_NAMESPACE + "targetsAsset")
    original_class = URIRef(TERM_NAMESPACE + "Equipment")
    typo_class = URIRef(TERM_NAMESPACE + "Equipmnt")
    old_triple = (property_iri, RDFS.range, original_class)
    if old_triple not in graph or typo_class in terms:
        raise ValueError("The range typo probe no longer matches the teaching ontology")
    changed_graph = Graph()
    for triple in graph:
        changed_graph.add(triple)
    changed_graph.remove(old_triple)
    changed_graph.add((property_iri, RDFS.range, typo_class))
    changed_terms = declared_terms(changed_graph)
    undeclared = local_references(changed_graph) - changed_terms
    if changed_terms != terms or undeclared != {typo_class}:
        raise ValueError("The range typo probe no longer isolates one missing declaration")
    return {
        "changed_axiom": "targetsAsset rdfs:range Equipment -> Equipmnt",
        "declared_terms_unchanged": len(changed_terms),
        "undeclared_local_iris": sorted(str(iri) for iri in undeclared),
        "note": "In-memory RDF reference check, not a full OWL 2 DL profile validation",
    }


def report() -> dict:
    graph = Graph().parse(ONTOLOGY, format="turtle")
    terms = declared_terms(graph)
    undeclared = local_references(graph) - terms
    if undeclared:
        raise ValueError(f"Undeclared local ontology references: {sorted(map(str, undeclared))}")
    labels: list[str] = []
    definitions: list[str] = []
    for term in terms:
        term_labels = list(graph.objects(term, RDFS.label))
        term_definitions = list(graph.objects(term, SKOS.definition))
        if len(term_labels) != 1 or term_labels[0].language != "zh":
            raise ValueError(f"Term needs one Chinese label: {term}")
        if not str(term_labels[0]).strip():
            raise ValueError(f"Empty label: {term}")
        if len(term_definitions) != 1 or term_definitions[0].language != "zh":
            raise ValueError(f"Term needs one Chinese definition: {term}")
        if not str(term_definitions[0]).strip():
            raise ValueError(f"Empty definition: {term}")
        labels.append(str(term_labels[0]))
        definitions.append(str(term_definitions[0]))
    for kind, values in (("label", labels), ("definition", definitions)):
        duplicates = [text for text, count in Counter(values).items() if count > 1]
        if duplicates:
            raise ValueError(f"Duplicate {kind}: {duplicates}")
    return {
        "metric": "one nonempty unique @zh label and definition per explicitly declared class or property in the local namespace",
        "term_namespace": TERM_NAMESPACE,
        "ontology_path": "examples/shared/ontology/ontology.ttl",
        "ontology_sha256": hashlib.sha256(ONTOLOGY.read_bytes()).hexdigest(),
        "checker_path": "examples/03-formalization/ch15-quality/check_quality.py",
        "checker_sha256": hashlib.sha256(CHECKER.read_bytes()).hexdigest(),
        "checked_term_iris": sorted(str(term) for term in terms),
        "local_reference_check": {
            "referenced_local_iris": len(local_references(graph)),
            "undeclared_local_iris": [],
            "range_typo_probe": range_typo_probe(graph, terms),
        },
        "explicit_triples": len(graph),
        "classes": sum(1 for term in terms if (term, RDF.type, OWL.Class) in graph),
        "object_properties": sum(1 for term in terms if (term, RDF.type, OWL.ObjectProperty) in graph),
        "datatype_properties": sum(1 for term in terms if (term, RDF.type, OWL.DatatypeProperty) in graph),
        "chinese_labels": len(labels),
        "chinese_definitions": len(definitions),
        "expert_review_coverage": "not_evaluated",
        "note": "Machine-readable documentation and local reference checks, not expert validation of semantic correctness",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare against saved report")
    parser.add_argument("--write", action="store_true", help="update the saved report after review")
    args = parser.parse_args()
    if args.check and args.write:
        parser.error("--check and --write are mutually exclusive")
    result = report()
    if args.check:
        saved = json.loads(SAVED.read_text(encoding="utf-8"))
        if saved != result:
            raise SystemExit("Term quality report differs from the saved result")
    output = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.write:
        temporary = SAVED.with_suffix(".json.tmp")
        temporary.write_text(output, encoding="utf-8")
        temporary.replace(SAVED)
    print(output, end="")


if __name__ == "__main__":
    main()
