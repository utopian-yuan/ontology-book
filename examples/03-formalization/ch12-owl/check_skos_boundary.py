"""Contrast subject indexing with OWL class membership in a small local graph.

The graph uses SKOS and DCMI term IRIs, but does not load their external
vocabularies or alter the main case. The topic hierarchy is queried with a
SPARQL property path; only the separate OWL subclass axiom changes typing.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from owlrl import DeductiveClosure, OWLRL_Semantics
from rdflib import Graph, Literal, Namespace, OWL, RDF, RDFS, SKOS, URIRef


HERE = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[3]
SAVED = HERE / "skos-boundary-results.json"
OB = Namespace("https://example.org/ontology-book/")
TOPIC = Namespace("https://example.org/ontology-book/topics/")
DCT = Namespace("http://purl.org/dc/terms/")
REVISION = OB["SKOS-PROC-07-r2"]
INDEX_ENTRY = OB["SKOS-INDEX-1"]


def example_graph() -> Graph:
    graph = Graph()
    graph.bind("ob", OB)
    graph.bind("topic", TOPIC)
    graph.bind("skos", SKOS)
    graph.bind("dct", DCT)

    graph.add((OB.EngineeringDocument, RDF.type, OWL.Class))
    graph.add((OB.ProcedureRevision, RDF.type, OWL.Class))
    graph.add((OB.ProcedureRevision, RDFS.subClassOf, OB.EngineeringDocument))
    graph.add((REVISION, RDF.type, OB.ProcedureRevision))

    graph.add((TOPIC.Scheme, RDF.type, SKOS.ConceptScheme))
    for concept, label in (
        (TOPIC.TechnicalMaterials, "工程资料"),
        (TOPIC.MaintenanceMaterials, "检修资料"),
        (TOPIC.ProcedureTopic, "检修规程主题"),
    ):
        graph.add((concept, RDF.type, SKOS.Concept))
        graph.add((concept, SKOS.prefLabel, Literal(label, lang="zh")))
        graph.add((concept, SKOS.inScheme, TOPIC.Scheme))
    graph.add((TOPIC.ProcedureTopic, SKOS.broader, TOPIC.MaintenanceMaterials))
    graph.add((TOPIC.MaintenanceMaterials, SKOS.broader, TOPIC.TechnicalMaterials))
    graph.add((REVISION, DCT.subject, TOPIC.ProcedureTopic))
    graph.add((INDEX_ENTRY, DCT.subject, TOPIC.ProcedureTopic))
    return graph


def is_engineering_document(graph: Graph, resource: URIRef) -> bool:
    return (resource, RDF.type, OB.EngineeringDocument) in graph


def report() -> dict:
    graph = example_graph()
    direct_broader_to_top = (
        TOPIC.ProcedureTopic, SKOS.broader, TOPIC.TechnicalMaterials
    ) in graph
    query = """
        PREFIX dct: <http://purl.org/dc/terms/>
        PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
        PREFIX topic: <https://example.org/ontology-book/topics/>
        SELECT DISTINCT ?resource WHERE {
          ?resource dct:subject/skos:broader+ topic:TechnicalMaterials .
        }
    """
    expanded = sorted(str(row.resource).rsplit("/", 1)[-1] for row in graph.query(query))
    before = {
        "revision_is_engineering_document": is_engineering_document(graph, REVISION),
        "index_is_engineering_document": is_engineering_document(graph, INDEX_ENTRY),
    }
    DeductiveClosure(OWLRL_Semantics).expand(graph)
    after = {
        "revision_is_engineering_document": is_engineering_document(graph, REVISION),
        "index_is_engineering_document": is_engineering_document(graph, INDEX_ENTRY),
    }
    return {
        "synthetic": True,
        "main_case_changed": False,
        "external_vocabulary_axioms_loaded": False,
        "direct_broader_to_top_asserted": direct_broader_to_top,
        "broader_path_resources": expanded,
        "before_owlrl": before,
        "after_owlrl": after,
        "boundary": (
            "The SPARQL path expands two explicit SKOS topic links; it does not "
            "classify resources as OWL classes. The revision gets its broader "
            "OWL type only from an independent subclass axiom. No real-world "
            "document status or external vocabulary semantics are established."
        ),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare with saved result")
    parser.add_argument("--write", action="store_true", help="update result after review")
    args = parser.parse_args()
    if args.check and args.write:
        parser.error("--check and --write are mutually exclusive")
    result = report()
    if args.check:
        saved = json.loads(SAVED.read_text(encoding="utf-8"))
        if saved != result:
            raise SystemExit("SKOS boundary result differs from the saved report")
    output = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.write:
        temporary = SAVED.with_suffix(".json.tmp")
        temporary.write_text(output, encoding="utf-8")
        temporary.replace(SAVED)
    print(output, end="")


if __name__ == "__main__":
    main()
