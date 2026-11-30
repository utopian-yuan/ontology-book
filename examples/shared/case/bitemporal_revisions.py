"""Query an author-written two-time counterfactual, separate from the main case."""

from __future__ import annotations

import argparse
import json
from datetime import date
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[3]
FIXTURE = HERE / "revision-history.json"
CASE = HERE / "records.json"
SAVED = HERE / "bitemporal-results.json"


def interval_contains(start: str, end: str | None, day: date) -> bool:
    return date.fromisoformat(start) <= day and (end is None or day < date.fromisoformat(end))


def validate_history(fixture: dict, records: dict) -> None:
    if fixture.get("synthetic") is not True or records.get("synthetic") is not True:
        raise ValueError("Both inputs must be explicitly synthetic")
    matches = [
        item for item in records["document_revisions"]
        if item["id"] == fixture["revision_id"] and item["applies_to_asset_id"] == fixture["asset_id"]
    ]
    if len(matches) != 1:
        raise ValueError("The hypothetical history needs one matching revision in the main case")
    history = fixture["history"]
    if len(history) != 2:
        raise ValueError("This teaching contrast needs exactly two known versions")
    first = history[0]
    original = matches[0]
    if any(first[key] != original[key] for key in ("effective_from", "effective_until", "status")):
        raise ValueError("The first history row differs from the main case's original revision")
    corrected = history[1]
    if any(corrected[key] != first[key] for key in ("effective_from", "status")):
        raise ValueError("This contrast changes the effective endpoint, not approval or start date")
    if corrected["effective_until"] == first["effective_until"]:
        raise ValueError("The later known version must correct the effective endpoint")
    previous_end = None
    for index, row in enumerate(history):
        recorded_from = date.fromisoformat(row["recorded_from"])
        recorded_until = date.fromisoformat(row["recorded_until"]) if row["recorded_until"] else None
        effective_from = date.fromisoformat(row["effective_from"])
        effective_until = date.fromisoformat(row["effective_until"]) if row["effective_until"] else None
        if recorded_until is not None and recorded_until <= recorded_from:
            raise ValueError("Record-time interval must be nonempty")
        if effective_until is not None and effective_until <= effective_from:
            raise ValueError("Effective-time interval must be nonempty")
        if index and recorded_from != previous_end:
            raise ValueError("This teaching history must have adjacent, nonoverlapping record periods")
        if index < len(history) - 1 and recorded_until is None:
            raise ValueError("Only the final record period may have an open end")
        previous_end = recorded_until
    if previous_end is not None:
        raise ValueError("The final record period must remain open in this example")


def answer(fixture: dict, business_on: date, known_on: date) -> list[str]:
    known_rows = [
        row for row in fixture["history"]
        if interval_contains(row["recorded_from"], row["recorded_until"], known_on)
    ]
    if len(known_rows) > 1:
        raise ValueError("More than one recorded version is visible at the same time")
    if not known_rows:
        return []
    row = known_rows[0]
    if row["status"] != "approved":
        return []
    return [fixture["revision_id"]] if interval_contains(
        row["effective_from"], row["effective_until"], business_on
    ) else []


def report() -> dict:
    fixture = json.loads(FIXTURE.read_text(encoding="utf-8"))
    records = json.loads(CASE.read_text(encoding="utf-8"))
    validate_history(fixture, records)
    questions = (
        ("2026-03-05", "2026-03-05"),
        ("2026-03-05", "2026-03-06"),
        ("2026-03-02", "2026-03-06"),
        ("2026-03-03", "2026-03-06"),
        ("2026-03-05", "2026-02-28"),
    )
    return {
        "synthetic": True,
        "main_snapshot_date": records["snapshot_date"],
        "revision_id": fixture["revision_id"],
        "recorded_versions": len(fixture["history"]),
        "changed_business_field": "effective_until",
        "approval_status_unchanged": True,
        "approval_withdrawal_simulated": False,
        "answers": [
            {
                "business_on": business_on,
                "known_on": known_on,
                "applicable_revisions": answer(
                    fixture, date.fromisoformat(business_on), date.fromisoformat(known_on)
                ),
            }
            for business_on, known_on in questions
        ],
        "boundary": "All record dates and the retroactive effective-until correction are author-written teaching assumptions; approval status stays approved, and this is not a source-system audit history.",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare with the reviewed saved result")
    parser.add_argument("--write", action="store_true", help="update the reviewed saved result")
    args = parser.parse_args()
    if args.check and args.write:
        parser.error("--check and --write are mutually exclusive")
    result = report()
    if args.check:
        saved = json.loads(SAVED.read_text(encoding="utf-8"))
        if result != saved:
            raise SystemExit("Two-time result differs from the reviewed saved result")
    output = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.write:
        temporary = SAVED.with_suffix(".json.tmp")
        temporary.write_text(output, encoding="utf-8")
        temporary.replace(SAVED)
    print(output, end="")


if __name__ == "__main__":
    main()
