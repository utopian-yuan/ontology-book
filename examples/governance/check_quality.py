"""Check machine-readable term documentation coverage in the teaching ontology."""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

from rdflib import Graph, OWL, RDF, RDFS, SKOS


HERE = Path(__file__).resolve().parent
ONTOLOGY = HERE.parent / "ontology" / "ontology.ttl"
TERM_TYPES = (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty)


def report() -> dict:
    graph = Graph().parse(ONTOLOGY, format="turtle")
    terms = {subject for category in TERM_TYPES for subject in graph.subjects(RDF.type, category)}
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
        "explicit_triples": len(graph),
        "classes": sum(1 for term in terms if (term, RDF.type, OWL.Class) in graph),
        "object_properties": sum(1 for term in terms if (term, RDF.type, OWL.ObjectProperty) in graph),
        "datatype_properties": sum(1 for term in terms if (term, RDF.type, OWL.DatatypeProperty) in graph),
        "chinese_labels": len(labels),
        "chinese_definitions": len(definitions),
        "human_reviewed_definitions": 0,
        "note": "Machine-readable presence check, not expert validation of semantic correctness",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare against saved report")
    args = parser.parse_args()
    result = report()
    if args.check:
        saved = json.loads((HERE / "quality-results.json").read_text(encoding="utf-8"))
        if saved != result:
            raise SystemExit("Term quality report differs from the saved result")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
