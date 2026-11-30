"""Run the five competency-question SPARQL queries without entailment."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from rdflib import Graph


HERE = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[3]
EXPECTED = ROOT / "examples" / "shared" / "case" / "expected-answers.json"
QUERIES = {
    "CQ-01_project_assets": "cq01.rq",
    "CQ-02_effective_procedures": "cq02.rq",
    "CQ-03_open_work_orders": "cq03.rq",
    "CQ-04_recorded_procedures_for_EQ-18": "cq04.rq",
    "CQ-05_component_events": "cq05.rq",
}


def run(graph: Graph | None = None) -> dict:
    if graph is None:
        graph = Graph().parse(ROOT / "examples" / "shared" / "ontology" / "data.ttl", format="turtle")
    answers = {}
    for key, filename in QUERIES.items():
        query = (HERE / "queries" / filename).read_text(encoding="utf-8")
        rows = graph.query(query)
        if key == "CQ-03_open_work_orders":
            answers[key] = [
                {"id": str(row.id), "assignee_id": str(row.assignee_id)}
                for row in rows
            ]
        else:
            answers[key] = [str(row.id) for row in rows]
    return answers


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare with independent expected answers")
    args = parser.parse_args()
    answers = run()
    print(json.dumps(answers, ensure_ascii=False, indent=2))
    if args.check:
        expected = json.loads(EXPECTED.read_text(encoding="utf-8"))
        if answers != expected:
            raise SystemExit("SPARQL answers differ from expected-answers.json")
        print("All five SPARQL answers match the expected fixture")


if __name__ == "__main__":
    main()
