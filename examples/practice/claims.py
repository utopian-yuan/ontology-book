"""Compare two reports of one statement with the statement itself, in memory."""
import json

from pyoxigraph import BlankNode, Literal, NamedNode, RdfFormat, Store
from pyshacl import validate
from rdflib import BNode, Graph, Literal as RDFLiteral, Namespace, SH, URIRef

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


# The list of expected scans comes from the hand-off, independently of the report.
SHAPE_GRAPH = Graph().parse(data=SHAPES, format="turtle")
EXPECTED = set(SHAPE_GRAPH.objects(B.SourceShape, SH.targetNode))


def page_node(term):
    if isinstance(term, NamedNode):
        return URIRef(term.value)
    if isinstance(term, BlankNode):
        return BNode(term.value)
    if isinstance(term, Literal):
        return RDFLiteral(term.value, lang=term.language,
                          datatype=None if term.language else URIRef(term.datatype.value))
    raise ValueError("本例的 RDF 1.1 页位投影不接受三元组项")


def labels(nodes):
    return sorted(str(node).removeprefix(str(B)) for node in nodes)


def inspect(data):
    store = Store()
    store.load(input=PREFIXES + data, format=RdfFormat.TURTLE)
    rows = list(store.query(QUERY))
    asserted = bool(store.query("PREFIX b: <https://example.org/bid/> ASK { " + STATEMENT + " }"))

    # Audit inventory independently. A different claim may still have a valid page.
    inventory = store.query("""
        PREFIX b: <https://example.org/bid/>
        PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
        SELECT ?scan ?term ?page WHERE {
          ?scan rdf:reifies ?term . OPTIONAL { ?scan b:fromPage ?page }
        }
    """)
    pages = Graph()
    registered, mismatches = set(), set()
    targets = {r["term"] for r in rows}
    for row in inventory:
        scan = page_node(row["scan"])
        registered.add(scan)
        if row["term"] not in targets:
            mismatches.add(scan)
        if row["page"] is not None:
            pages.add((scan, B.fromPage, page_node(row["page"])))
    _, report, _ = validate(pages, shacl_graph=SHAPE_GRAPH)
    def failures(component):
        return {report.value(r, SH.focusNode)
                for r in report.subjects(SH.sourceConstraintComponent, component)}
    missing = failures(SH.MinCountConstraintComponent)
    invalid = failures(SH.NodeKindConstraintComponent)
    return {
        "rows": len(rows), "scans": len(registered),
        "matching_scans": len({r["scan"] for r in rows}), "terms": len(targets),
        "asserted": asserted, "missing_scan": labels(EXPECTED - registered),
        "missing_page": labels(missing & registered), "invalid_page": labels(invalid),
        "other_statement": labels(mismatches), "shacl_focus": labels(missing | invalid),
    }


def replay():
    both = SCAN_1 + "\n" + SCAN_2
    assertion = "\n" + STATEMENT + " ."
    return {
        "collected": inspect(both + PAGE),
        "published": inspect(both + PAGE + assertion),
        "missing_page": inspect(both + " ." + assertion),
        "missing_scan": inspect(SCAN_1 + assertion),
        "two_pages": inspect(both + " ; b:fromPage b:YS-A-p1, b:YS-A-p2 ." + assertion),
        "literal_page": inspect(both + ' ; b:fromPage "p1" .' + assertion),
        "other_contract": inspect(SCAN_1 + "\n" + SCAN_2.replace("b:HT-A", "b:HT-B") + PAGE + assertion),
    }


if __name__ == "__main__":
    print(json.dumps(replay(), indent=2))
