"""Compare unpaired dates on a revision with dated applicability records.

This is an independent, synthetic extension of the book's case. It does not
change the main ontology, instance graph, five competency questions, or claims.
"""

from __future__ import annotations

import argparse
import json
from datetime import date
from pathlib import Path

from rdflib import Graph, Literal, Namespace, RDF, Variable, XSD


HERE = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[3]
SAVED = HERE / "applicability-pattern-results.json"
OB = Namespace("https://example.org/ontology-book/")
PAT = Namespace("https://example.org/ontology-book/pattern/")

DIRECT_QUERY = """
PREFIX ob: <https://example.org/ontology-book/>
SELECT ?id ?start WHERE {
  ?revision a ob:ProcedureRevision ;
            ob:recordId ?id ;
            ob:status "approved" ;
            ob:appliesToAsset ?asset ;
            ob:effectiveFrom ?start .
  FILTER (?start <= ?day)
}
ORDER BY ?id ?start
"""

QUALIFIED_QUERY = """
PREFIX ob: <https://example.org/ontology-book/>
PREFIX pat: <https://example.org/ontology-book/pattern/>
SELECT ?id ?start WHERE {
  ?applicability a pat:Applicability ;
                 pat:revision ?revision ;
                 pat:asset ?asset ;
                 pat:effectiveFrom ?start .
  ?revision a ob:ProcedureRevision ;
            ob:recordId ?id ;
            ob:status "approved" .
  FILTER (?start <= ?day)
}
ORDER BY ?id ?start
"""


def day_literal(value: str) -> Literal:
    return Literal(date.fromisoformat(value).isoformat(), datatype=XSD.date)


def base_graph() -> Graph:
    graph = Graph()
    graph.bind("ob", OB)
    graph.bind("pat", PAT)
    revision = OB["PROC-07@r2"]
    graph.add((revision, RDF.type, OB.ProcedureRevision))
    graph.add((revision, OB.recordId, Literal("PROC-07@r2")))
    graph.add((revision, OB.status, Literal("approved")))
    return graph


def direct_graph() -> Graph:
    graph = base_graph()
    revision = OB["PROC-07@r2"]
    for asset in ("EQ-17", "EQ-18"):
        graph.add((revision, OB.appliesToAsset, OB[asset]))
    for start in ("2026-03-01", "2026-03-10"):
        graph.add((revision, OB.effectiveFrom, day_literal(start)))
    return graph


def qualified_graph() -> Graph:
    graph = base_graph()
    for record, asset, start in (
        ("APP-EQ17", "EQ-17", "2026-03-01"),
        ("APP-EQ18", "EQ-18", "2026-03-10"),
    ):
        node = PAT[record]
        graph.add((node, RDF.type, PAT.Applicability))
        graph.add((node, PAT.revision, OB["PROC-07@r2"]))
        graph.add((node, PAT.asset, OB[asset]))
        graph.add((node, PAT.effectiveFrom, day_literal(start)))
    return graph


def matches(graph: Graph, query: str, asset: str, on: str) -> list[dict[str, str]]:
    if asset not in {"EQ-17", "EQ-18"}:
        raise ValueError(f"Unexpected teaching asset: {asset}")
    bindings = {
        Variable("asset"): OB[asset],
        Variable("day"): day_literal(on),
    }
    return [
        {"revision": str(row.id), "effective_from": str(row.start)}
        for row in graph.query(query, initBindings=bindings)
    ]


def report() -> dict:
    direct = direct_graph()
    qualified = qualified_graph()
    scenarios = []
    for asset, on, expected in (
        ("EQ-17", "2026-03-05", ["PROC-07@r2"]),
        ("EQ-18", "2026-03-05", []),
        ("EQ-18", "2026-03-12", ["PROC-07@r2"]),
    ):
        direct_rows = matches(direct, DIRECT_QUERY, asset, on)
        qualified_rows = matches(qualified, QUALIFIED_QUERY, asset, on)
        scenarios.append({
            "asset": asset,
            "on": on,
            "expected_revisions": expected,
            "direct_model_matches": direct_rows,
            "qualified_model_matches": qualified_rows,
            "direct_model_agrees": sorted({row["revision"] for row in direct_rows}) == expected,
            "qualified_model_agrees": sorted({row["revision"] for row in qualified_rows}) == expected,
        })
    return {
        "synthetic": True,
        "changed_main_case": False,
        "hypothesis": "The same revision starts applying to EQ-17 on March 1 and EQ-18 on March 10.",
        "direct_graph_triples": len(direct),
        "qualified_graph_triples": len(qualified),
        "scenarios": scenarios,
        "boundary": "The pat: terms are a local teaching proposal, not part of ontology.ttl. The example does not verify source approval, end dates, overlapping revisions, permissions, or a production migration.",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare with saved result")
    parser.add_argument("--write", action="store_true", help="update the saved result after review")
    args = parser.parse_args()
    if args.check and args.write:
        parser.error("--check and --write are mutually exclusive")
    result = report()
    if args.check:
        saved = json.loads(SAVED.read_text(encoding="utf-8"))
        if saved != result:
            raise SystemExit("Applicability pattern result differs from the saved report")
    output = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.write:
        temporary = SAVED.with_suffix(".json.tmp")
        temporary.write_text(output, encoding="utf-8")
        temporary.replace(SAVED)
    print(output, end="")


if __name__ == "__main__":
    main()
