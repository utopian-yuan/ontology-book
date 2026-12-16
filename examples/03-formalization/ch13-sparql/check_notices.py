"""Replay two as-of queries, then remove only the deadline replacement link."""
import argparse
import json
from collections import defaultdict
from pathlib import Path

from rdflib import Graph, Namespace

HERE = Path(__file__).resolve().parent / "notice-versions"
BID = Namespace("https://example.org/tender-response/")
GZ = Namespace("https://example.org/tender-response/guangzhou/")


def read_rows(graph: Graph) -> dict[str, list]:
    rows = defaultdict(list)
    for row in graph.query((HERE / "as-of.rq").read_text(encoding="utf-8")):
        rows[str(row.asOf)].append((str(row.topic), str(row.requirement)))
    return {day: sorted(pairs) for day, pairs in rows.items()}


def compare() -> dict:
    graph = Graph().parse(HERE / "guangzhou.ttl", format="turtle")
    original = read_rows(graph)
    graph.remove((GZ.deadline2, BID.replaces, GZ.deadline1))
    return {"original": original, "without_replacement": read_rows(graph)}


def verify(result: dict) -> None:
    before, after = "2025-09-29", "2025-10-01"
    old = ("投标截止", "2025-10-09 09:30（北京时间）")
    new = ("投标截止", "2025-10-16 09:30（北京时间）")
    joint = ("联合体投标", "本采购包不接受联合体投标")
    original = result["original"]
    later = original[after]
    if original[before] != sorted([old, joint]) or len(later) != 4:
        raise ValueError("Unexpected number or content of applicable clauses")
    if joint not in later or new not in later or old in later:
        raise ValueError("Deadline change must leave the joint-bid clause intact")
    if result["without_replacement"] != {before: original[before], after: sorted(later + [old])}:
        raise ValueError("Removing the link should restore only the old deadline on October 1")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    results = compare()
    if parser.parse_args().check:
        verify(results)
    print(json.dumps(results, ensure_ascii=False, indent=2))
