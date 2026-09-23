"""Load the synthetic CSV snapshots into SQLite and check their RDF mapping."""

from __future__ import annotations

import csv
import json
import sqlite3

from rdflib import Graph, URIRef

from verify_ingest import (
    HERE,
    OB,
    SOURCES,
    approved_claims,
    parse_time,
    read_fixture,
    verify_sources,
)


def load_snapshots(connection: sqlite3.Connection, sources: list[dict]) -> int:
    connection.execute(
        """
        CREATE TABLE work_order_snapshot (
            source_version TEXT NOT NULL,
            work_order_id TEXT NOT NULL,
            asset_id TEXT NOT NULL,
            status TEXT NOT NULL,
            assignee_id TEXT NOT NULL,
            PRIMARY KEY (source_version, work_order_id)
        )
        """
    )
    count = 0
    for source in sources:
        if source["format"] != "csv":
            continue
        with (SOURCES / source["file"]).open(newline="", encoding="utf-8") as handle:
            for row in csv.DictReader(handle):
                connection.execute(
                    """INSERT INTO work_order_snapshot
                       (source_version, work_order_id, asset_id, status, assignee_id)
                       VALUES (?, ?, ?, ?, ?)""",
                    (
                        source["id"],
                        row["work_order_id"],
                        row["asset_id"],
                        row["status"],
                        row["assignee_id"],
                    ),
                )
                count += 1
    return count


def map_claims(connection: sqlite3.Connection, claims: list[dict]) -> list[dict]:
    mapped = []
    for claim in claims:
        if claim["predicate"] != "targetsAsset":
            continue
        row = connection.execute(
            """SELECT work_order_id, asset_id FROM work_order_snapshot
               WHERE source_version = ? AND work_order_id = ?""",
            (claim["source_version"], claim["subject"]),
        ).fetchone()
        if row is None or row["asset_id"] != claim["object"]:
            raise ValueError(f"Database row does not support {claim['id']}")
        mapped.append(
            {
                "claim_id": claim["id"],
                "source_version": claim["source_version"],
                "source_key": [claim["source_version"], row["work_order_id"]],
                "triple": [
                    str(OB[row["work_order_id"]]),
                    str(OB.targetsAsset),
                    str(OB[row["asset_id"]]),
                ],
            }
        )
    return mapped


def main() -> None:
    sources, claims = read_fixture()
    verify_sources(sources, claims)
    connection = sqlite3.connect(":memory:")
    try:
        connection.row_factory = sqlite3.Row
        row_count = load_snapshots(connection, sources)
        mapped = map_claims(connection, claims)
    finally:
        connection.close()
    if row_count != len(mapped):
        raise ValueError("Every synthetic work-order row needs a reviewed candidate")

    expected = json.loads((HERE / "expected-snapshots.json").read_text(encoding="utf-8"))
    current = approved_claims(claims, parse_time(expected["current"]["as_of"]))
    current_work_order = [claim for claim in current if claim["predicate"] == "targetsAsset"]
    if len(current_work_order) != 1:
        raise ValueError("Expected exactly one approved work-order target in this fixture")
    approved = current_work_order[0]
    if approved["id"] not in {item["claim_id"] for item in mapped}:
        raise ValueError("Approved work-order claim lacks a mapped database row")

    published = Graph().parse(HERE / "accepted-facts.ttl", format="turtle")
    accepted_triple = (OB[approved["subject"]], OB.targetsAsset, OB[approved["object"]])
    if accepted_triple not in published:
        raise ValueError("Published graph lacks the approved work-order target")
    if any(
        tuple(URIRef(part) for part in item["triple"]) in published
        for item in mapped
        if item["claim_id"] != approved["id"]
    ):
        raise ValueError("A superseded work-order target was published")

    result = {
        "synthetic": True,
        "database": "temporary in-memory SQLite loaded from versioned CSV files",
        "source_rows": row_count,
        "mapped_claims": mapped,
        "current_approved_claim": approved["id"],
        "current_published_target": approved["object"],
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
