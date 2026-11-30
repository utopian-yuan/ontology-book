"""Compare raw source rows with an as-of reviewed SQLite relation.

This is a local SQL experiment, not an Ontop, R2RML, or RDF server test.
"""

from __future__ import annotations

import argparse
import json
import sqlite3
import sys
from datetime import timezone
from pathlib import Path

from rdflib import Graph


ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
INGEST = ROOT / "examples" / "04-applications" / "ch16-ingest"
OUTPUT = HERE / "reviewed-relational-view-results.json"

sys.path.insert(0, str(INGEST))
from sqlite_mapping import load_snapshots, map_claims  # noqa: E402
from verify_ingest import (  # noqa: E402
    OB,
    approved_claims,
    parse_time,
    read_fixture,
    verify_sources,
)


def utc_text(value: str) -> str:
    """Use one sortable UTC representation for the SQL interval comparison."""
    return parse_time(value).astimezone(timezone.utc).isoformat(timespec="seconds")


def build_relation(connection: sqlite3.Connection, claims: list[dict]) -> None:
    connection.executescript(
        """
        CREATE TABLE work_order_claim (
            claim_id TEXT PRIMARY KEY,
            source_version TEXT NOT NULL,
            work_order_id TEXT NOT NULL,
            asset_id TEXT NOT NULL
        );
        CREATE TABLE review_decision (
            claim_id TEXT NOT NULL,
            decision_at TEXT NOT NULL,
            state TEXT NOT NULL,
            PRIMARY KEY (claim_id, decision_at)
        );
        CREATE VIEW reviewed_work_order_period AS
        WITH ordered_decisions AS (
            SELECT c.claim_id, s.source_version, s.work_order_id, s.asset_id,
                   d.state, d.decision_at AS approved_from,
                   LEAD(d.decision_at) OVER (
                       PARTITION BY c.claim_id ORDER BY d.decision_at
                   ) AS approved_until
            FROM work_order_snapshot AS s
            JOIN work_order_claim AS c
              ON c.source_version = s.source_version
             AND c.work_order_id = s.work_order_id
             AND c.asset_id = s.asset_id
            JOIN review_decision AS d ON d.claim_id = c.claim_id
        )
        SELECT claim_id, source_version, work_order_id, asset_id,
               approved_from, approved_until
        FROM ordered_decisions
        WHERE state = 'approved';
        """
    )
    for claim in claims:
        if claim["predicate"] != "targetsAsset":
            continue
        connection.execute(
            "INSERT INTO work_order_claim VALUES (?, ?, ?, ?)",
            (claim["id"], claim["source_version"], claim["subject"], claim["object"]),
        )
        for decision in claim["decisions"]:
            connection.execute(
                "INSERT INTO review_decision VALUES (?, ?, ?)",
                (claim["id"], utc_text(decision["at"]), decision["state"]),
            )


def reviewed_at(connection: sqlite3.Connection, as_of: str) -> list[dict]:
    rows = connection.execute(
        """SELECT claim_id, source_version, work_order_id, asset_id
           FROM reviewed_work_order_period
           WHERE work_order_id = 'WO-04'
             AND approved_from <= ?
             AND (approved_until IS NULL OR ? < approved_until)
           ORDER BY claim_id""",
        (utc_text(as_of), utc_text(as_of)),
    ).fetchall()
    return [dict(row) for row in rows]


def report() -> dict:
    sources, claims = read_fixture()
    verify_sources(sources, claims)
    fixtures = json.loads((INGEST / "expected-snapshots.json").read_text(encoding="utf-8"))
    points = {
        "early": fixtures["early"]["as_of"],
        "gap_after_retraction": "2026-03-05T09:02:00Z",
        "current": fixtures["current"]["as_of"],
    }
    # approved_claims validates the entire loaded decision history, including
    # events later than each requested snapshot.
    approved_by_point = {
        name: [claim for claim in approved_claims(claims, parse_time(as_of))
               if claim["predicate"] == "targetsAsset"]
        for name, as_of in points.items()
    }
    connection = sqlite3.connect(":memory:")
    connection.row_factory = sqlite3.Row
    try:
        source_count = load_snapshots(connection, sources)
        mapped = map_claims(connection, claims)
        build_relation(connection, claims)
        raw_rows = [
            dict(row) for row in connection.execute(
                """SELECT source_version, work_order_id, asset_id
                   FROM work_order_snapshot WHERE work_order_id = 'WO-04'
                   ORDER BY source_version"""
            )
        ]
        periods = [
            dict(row) for row in connection.execute(
                """SELECT * FROM reviewed_work_order_period ORDER BY claim_id"""
            )
        ]
        snapshots = {
            name: {"as_of": as_of, "rows": reviewed_at(connection, as_of)}
            for name, as_of in points.items()
        }
    finally:
        connection.close()

    if source_count != 2 or len(mapped) != 2:
        raise ValueError("The two versioned work-order source rows changed")
    if [(row["source_version"], row["asset_id"]) for row in raw_rows] != [
        ("WO-SOURCE-v1", "EQ-18"), ("WO-SOURCE-v2", "EQ-17")
    ]:
        raise ValueError("The raw source rows no longer show the correction")
    unfiltered_view_targets = [row["asset_id"] for row in periods]
    if unfiltered_view_targets != ["EQ-18", "EQ-17"]:
        raise ValueError("The unfiltered reviewed-period view no longer exposes both intervals")
    expected_claims = {
        "early": ["CL-001"], "gap_after_retraction": [], "current": ["CL-002"]
    }
    for name, snapshot in snapshots.items():
        actual_ids = [row["claim_id"] for row in snapshot["rows"]]
        reviewed_ids = sorted(claim["id"] for claim in approved_by_point[name])
        if actual_ids != expected_claims[name] or actual_ids != reviewed_ids:
            raise ValueError(f"SQLite review view disagrees with the audited ledger at {name}")
    if [row["asset_id"] for row in snapshots["current"]["rows"]] != ["EQ-17"]:
        raise ValueError("The current SQL view does not select the corrected target")

    published = Graph().parse(INGEST / "accepted-facts.ttl", format="turtle")
    published_targets = sorted(
        str(obj)[len(str(OB)):]
        for obj in published.objects(OB["WO-04"], OB.targetsAsset)
    )
    if published_targets != ["EQ-17"]:
        raise ValueError("The saved current RDF publication differs from the SQL view")

    return {
        "synthetic": True,
        "database": "temporary in-memory SQLite",
        "raw_source_rows": raw_rows,
        "approved_periods": periods,
        "unfiltered_view_targets": unfiltered_view_targets,
        "snapshots": snapshots,
        "published_current_targets": published_targets,
        "sqlite_view_tested": True,
        "ontop_tested": False,
        "r2rml_tested": False,
        "external_database_tested": False,
        "cache_permissions_and_transactions_tested": False,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare with the saved result")
    parser.add_argument("--write", action="store_true", help="save the reviewed result")
    args = parser.parse_args()
    if args.check and args.write:
        parser.error("--check and --write are mutually exclusive")
    result = report()
    if args.check:
        if result != json.loads(OUTPUT.read_text(encoding="utf-8")):
            raise SystemExit("Reviewed relational view result differs from the saved result")
    elif args.write:
        temporary = OUTPUT.with_suffix(".json.tmp")
        temporary.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        temporary.replace(OUTPUT)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
