"""Compare counting receipt rows and counting photographs (section 13.2.1)."""
import argparse
import json

from rdflib import Graph, Literal, Namespace

W = Namespace("https://example.org/receipt/")
DATA = """
@prefix w: <https://example.org/receipt/> .
w:L1 w:warehouse w:A ; w:boxes 10 ; w:photo w:P1, w:P2 .
w:L2 w:warehouse w:B ; w:boxes 10 ; w:photo w:P3 .
"""

QUERIES = {
    "all": "SELECT (SUM(?boxes) AS ?total) WHERE { ?line w:boxes ?boxes }",
    "join": """SELECT (SUM(?boxes) AS ?total) WHERE {
        ?line w:boxes ?boxes ; w:photo ?photo
    }""",
    "distinct_value": """SELECT (SUM(DISTINCT ?boxes) AS ?total) WHERE {
        ?line w:boxes ?boxes ; w:photo ?photo
    }""",
    "with_photo": """SELECT (SUM(?boxes) AS ?total) WHERE {
        ?line w:boxes ?boxes .
        FILTER EXISTS { ?line w:photo ?photo }
    }""",
}


def totals(graph: Graph) -> dict[str, int]:
    result = {}
    for key, query in QUERIES.items():
        (row,) = graph.query(query, initNs={"w": W})
        result[key] = int(row.total)
    return result


def compare() -> dict:
    graph = Graph().parse(data=DATA, format="turtle")
    result = {"original": totals(graph)}
    graph.remove((W.L2, W.photo, W.P3))
    result["without_P3"] = totals(graph)
    graph.remove((W.L1, W.photo, W.P2))
    result["only_P1"] = totals(graph)
    graph.add((W.L1, W.boxes, Literal(12)))
    result["two_quantities"] = totals(graph)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    actual = compare()
    expected = {
        "original": dict(all=20, join=30, distinct_value=10, with_photo=20),
        "without_P3": dict(all=20, join=20, distinct_value=10, with_photo=10),
        "only_P1": dict(all=20, join=10, distinct_value=10, with_photo=10),
        "two_quantities": dict(all=32, join=22, distinct_value=22, with_photo=22),
    }
    print(json.dumps(actual, indent=2))
    if args.check and actual != expected:
        raise SystemExit("Receipt totals do not match the four teaching cases")
