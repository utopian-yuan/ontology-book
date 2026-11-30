"""Resolve three synthetic OWL import documents through a fixed local catalog.

This teaching resolver never dereferences example.org and is not a general
OWL 2 parser. It makes loading the import closure and reasoning separate steps.
"""

from __future__ import annotations

import json
from pathlib import Path

from owlrl import DeductiveClosure, OWLRL_Semantics
from rdflib import Graph, Namespace, OWL, RDF, URIRef


HERE = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[4]
BASE = "https://example.org/ontology-book/import-demo/"
DEMO = Namespace(BASE + "terms/")
CATALOG = {
    URIRef(BASE + "application/2026-09-23"): (URIRef(BASE + "application"), HERE / "application.ttl"),
    URIRef(BASE + "extension/2026-09-23"): (URIRef(BASE + "extension"), HERE / "extension.ttl"),
    URIRef(BASE + "core/2026-09-23"): (URIRef(BASE + "core"), HERE / "core.ttl"),
}
ENTRY = URIRef(BASE + "application/2026-09-23")
ASSET_TYPE = (DEMO["EQ-17"], RDF.type, DEMO.Asset)


def load_document(version_iri: URIRef, catalog: dict = CATALOG) -> Graph:
    if version_iri not in catalog:
        raise ValueError(f"No local document for import IRI: {version_iri}")
    ontology_iri, path = catalog[version_iri]
    graph = Graph().parse(path, format="turtle")
    headers = set(graph.subjects(RDF.type, OWL.Ontology))
    if headers != {ontology_iri} or (ontology_iri, OWL.versionIRI, version_iri) not in graph:
        raise ValueError(f"Local document does not declare the expected ontology/version: {path.name}")
    if any(subject != ontology_iri for subject in graph.subjects(OWL.imports, None)):
        raise ValueError(f"Import declaration is not on the ontology header: {path.name}")
    return graph


def load_import_closure(entry: URIRef, catalog: dict = CATALOG) -> tuple[Graph, list[str]]:
    combined = Graph()
    pending = [entry]
    visited: set[URIRef] = set()
    loaded: list[str] = []
    while pending:
        version_iri = pending.pop(0)
        if version_iri in visited:
            continue
        document = load_document(version_iri, catalog)
        visited.add(version_iri)
        loaded.append(catalog[version_iri][1].stem)
        combined += document
        ontology_iri = catalog[version_iri][0]
        for target in document.objects(ontology_iri, OWL.imports):
            if not isinstance(target, URIRef):
                raise ValueError(f"Import target must be an IRI: {target}")
            pending.append(target)
    return combined, loaded


def reasoned(graph: Graph) -> Graph:
    result = Graph()
    result += graph
    DeductiveClosure(OWLRL_Semantics).expand(result)
    return result


def check() -> dict:
    entry_graph = load_document(ENTRY)
    closure, loaded = load_import_closure(ENTRY)
    expected_imports = {
        "application": {URIRef(BASE + "extension/2026-09-23")},
        "extension": {URIRef(BASE + "core/2026-09-23")},
        "core": set(),
    }
    for version_iri, (ontology_iri, path) in CATALOG.items():
        document = load_document(version_iri)
        if set(document.objects(ontology_iri, OWL.imports)) != expected_imports[path.stem]:
            raise AssertionError(f"The teaching import topology changed: {path.name}")
    entry_after_reasoning = ASSET_TYPE in reasoned(entry_graph)
    closure_before_reasoning = ASSET_TYPE in closure
    closure_after_reasoning = ASSET_TYPE in reasoned(closure)

    if loaded != ["application", "extension", "core"]:
        raise AssertionError(f"Unexpected transitive import order: {loaded}")
    if len(entry_graph) != 4 or len(closure) != 17:
        raise AssertionError("The documented explicit triple counts changed")
    if entry_after_reasoning or closure_before_reasoning or not closure_after_reasoning:
        raise AssertionError("Import loading and class entailment were not kept separate")

    incomplete_catalog = {iri: value for iri, value in CATALOG.items() if iri != URIRef(BASE + "core/2026-09-23")}
    try:
        load_import_closure(ENTRY, incomplete_catalog)
    except ValueError as error:
        if "No local document for import IRI" not in str(error):
            raise
        missing_import_rejected = True
    else:
        raise AssertionError("An unresolved transitive import was silently accepted")

    return {
        "entry_only_triples": len(entry_graph),
        "import_closure_triples": len(closure),
        "loaded_documents": loaded,
        "EQ-17_is_Asset": {
            "entry_only_after_owlrl": entry_after_reasoning,
            "closure_before_owlrl": closure_before_reasoning,
            "closure_after_owlrl": closure_after_reasoning,
        },
        "missing_import_rejected": missing_import_rejected,
    }


if __name__ == "__main__":
    print(json.dumps(check(), ensure_ascii=False, indent=2))
