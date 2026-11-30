"""Contrast rule versions selected by event date and evaluation date.

All rules, events and dates are author-written. This program does not choose a
business policy, approve a rule, or execute an action.
"""

from __future__ import annotations

import argparse
import json
from datetime import date
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[3]
FIXTURE = HERE / "rule-version-contrast.json"
SAVED = HERE / "rule-version-results.json"


def parse_day(value: str) -> date:
    return date.fromisoformat(value)


def validate_fixture(fixture: dict) -> None:
    if fixture.get("synthetic") is not True:
        raise ValueError("Rule-version example must be marked synthetic")
    versions = fixture["rule_versions"]
    if len(versions) != 2 or len({item["id"] for item in versions}) != 2:
        raise ValueError("This teaching contrast needs two distinct rule versions")
    first, second = versions
    if first["effective_until"] != second["effective_from"]:
        raise ValueError("Rule versions must meet at the same boundary day")
    if parse_day(first["effective_from"]) >= parse_day(first["effective_until"]):
        raise ValueError("First rule interval must be nonempty")
    if second["effective_until"] is not None:
        raise ValueError("Second rule interval must have an open end")
    if len({row["id"] for row in fixture["cases"]}) != len(fixture["cases"]):
        raise ValueError("Case IDs must be distinct")
    for row in fixture["cases"]:
        if parse_day(row["evaluated_on"]) < parse_day(row["occurred_on"]):
            raise ValueError("This contrast assumes evaluation after the event")


def select_version(versions: list[dict], on_day: date) -> dict:
    matches = [
        item for item in versions
        if parse_day(item["effective_from"]) <= on_day
        and (item["effective_until"] is None or on_day < parse_day(item["effective_until"]))
    ]
    if len(matches) != 1:
        raise ValueError("Expected exactly one candidate rule at this date")
    return matches[0]


def report() -> dict:
    fixture = json.loads(FIXTURE.read_text(encoding="utf-8"))
    validate_fixture(fixture)
    versions = fixture["rule_versions"]
    cases = []
    for row in fixture["cases"]:
        by_event = select_version(versions, parse_day(row["occurred_on"]))
        by_evaluation = select_version(versions, parse_day(row["evaluated_on"]))
        cases.append({
            "id": row["id"],
            "occurred_on": row["occurred_on"],
            "evaluated_on": row["evaluated_on"],
            "by_event_date": {
                "rule_version": by_event["id"],
                "candidate_output": by_event["candidate_output"],
            },
            "by_evaluation_date": {
                "rule_version": by_evaluation["id"],
                "candidate_output": by_evaluation["candidate_output"],
            },
            "versions_differ": by_event["id"] != by_evaluation["id"],
        })
    return {
        "synthetic": True,
        "rule_family": fixture["rule_family"],
        "rule_versions": versions,
        "cases": cases,
        "selection_policy_approved": False,
        "source_or_identity_verified": False,
        "action_executed": False,
        "boundary": "The dates and outputs are teaching assumptions. A responsible owner must choose the time basis, approve rule versions, and authorize any later action.",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare with the saved teaching report")
    parser.add_argument("--write", action="store_true", help="update the saved teaching report")
    args = parser.parse_args()
    if args.check and args.write:
        parser.error("--check and --write are mutually exclusive")
    result = report()
    if args.check:
        saved = json.loads(SAVED.read_text(encoding="utf-8"))
        if result != saved:
            raise SystemExit("Rule-version contrast differs from the saved report")
    output = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.write:
        temporary = SAVED.with_suffix(".json.tmp")
        temporary.write_text(output, encoding="utf-8")
        temporary.replace(SAVED)
    print(output, end="")


if __name__ == "__main__":
    main()
