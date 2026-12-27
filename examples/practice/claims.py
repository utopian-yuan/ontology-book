"""Compare two reports of one statement with the statement itself, in memory."""
import json

from pyoxigraph import RdfFormat, Store
from pyshacl import validate
from rdflib import Graph, Namespace, SH, URIRef

B = Namespace("https://example.org/bid/")
PREFIXES = """@prefix b: <https://example.org/bid/> .
@prefix rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
"""
STATEMENT = "b:YS-A b:basedOn b:HT-A"
SCAN_1 = f"b:scan1 rdf:reifies <<( {STATEMENT} )>> ; b:fromPage b:YS-A-p1 ."
SCAN_2 = f"b:scan2 rdf:reifies <<( {STATEMENT} )>>"
PAGE = " ; b:fromPage b:YS-A-p1 ."
QUERY = """
PREFIX b: <https://example.org/bid/>
PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
SELECT ?scan ?term ?page WHERE {
  ?scan rdf:reifies ?term .
  FILTER(isTRIPLE(?term) && SUBJECT(?term) = b:YS-A &&
         PREDICATE(?term) = b:basedOn && OBJECT(?term) = b:HT-A)
  OPTIONAL { ?scan b:fromPage ?page }
} ORDER BY ?scan
"""
SHAPES = """
@prefix b: <https://example.org/bid/> .
@prefix sh: <http://www.w3.org/ns/shacl#> .
b:SourceShape a sh:NodeShape ;
    sh:targetNode b:scan1, b:scan2 ;
    sh:property [ sh:path b:fromPage ; sh:minCount 1 ; sh:nodeKind sh:IRI ] .
"""


def inspect(data):
    store = Store()
    store.load(input=PREFIXES + data, format=RdfFormat.TURTLE)
    rows = list(store.query(QUERY))
    asserted = bool(store.query("PREFIX b: <https://example.org/bid/> ASK { " + STATEMENT + " }"))

    # Use the independently supplied inventory as targets, even if a scan disappears.
    # Project only page links to the RDF 1.1 validator, never the triple terms.
    pages = Graph()
    for row in rows:
        if row["page"] is not None:
            pages.add((URIRef(row["scan"].value), B.fromPage, URIRef(row["page"].value)))
    _, report, _ = validate(pages, shacl_graph=Graph().parse(data=SHAPES, format="turtle"))
    missing = sorted(str(node).removeprefix(str(B)) for node in report.objects(None, SH.focusNode))
    return {"scans": len(rows), "terms": len({row["term"] for row in rows}),
            "asserted": asserted, "missing_page": missing}


def replay():
    both = SCAN_1 + "\n" + SCAN_2
    assertion = "\n" + STATEMENT + " ."
    return {
        "collected": inspect(both + PAGE),
        "published": inspect(both + PAGE + assertion),
        "missing_page": inspect(both + " ." + assertion),
        "missing_scan": inspect(SCAN_1 + assertion),
    }


if __name__ == "__main__":
    print(json.dumps(replay(), indent=2))
