"""Requery CQ-02 at synthetic review times without changing the source ledger.

The ledger has review-decision timestamps, but no candidate-ingestion or
database transaction timestamps. This is a publication-eligibility timeline,
not a full bitemporal history of the source system.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from run_pipeline import read_fixture, reviewed_view, run_queries, verify_sources
from verify_ingest import approved_claims, parse_time, state_as_of


HERE = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[3]
SAVED = HERE / "review-timeline-results.json"
REVISION = "PROC-07@r2"
TIMES = (
    "2026-03-05T09:09:30Z",
    "2026-03-05T09:10:30Z",
    "2026-03-05T09:15:30Z",
    "2026-03-05T09:16:30Z",
    "2026-03-05T09:17:30Z",
)


def report() -> dict:
    sources, claims = read_fixture()
    verify_sources(sources, claims)
    revision_claims = {item["id"]: item for item in claims if item["subject"] == REVISION}
    if set(revision_claims) != {"CL-003", "CL-004", "CL-005", "CL-006", "CL-007"}:
        raise ValueError("The revision's review claims changed")
    if (
        revision_claims["CL-006"]["object"] != "2026-03-01"
        or revision_claims["CL-007"]["object"] != "2026-02-27"
    ):
        raise ValueError("The revision's source-reported business dates changed")
    if any("created_at" in item or "ingested_at" in item for item in claims):
        raise ValueError("The fixture now records candidate arrival and needs a new time analysis")

    observations = []
    for time in TIMES:
        at = parse_time(time)
        accepted = approved_claims(claims, at)
        accepted_revision_ids = sorted(
            item["id"] for item in accepted if item["subject"] == REVISION
        )
        graph = reviewed_view(claims, accepted)
        answer = run_queries(graph)["CQ-02_effective_procedures"]
        observations.append({
            "review_as_of": time,
            "approved_revision_claim_ids": accepted_revision_ids,
            "CL-004_review_state": state_as_of(revision_claims["CL-004"], at),
            "CQ-02_answer": answer,
            "approvedAt_claim_published": "CL-007" in accepted_revision_ids,
        })

    if [item["approved_revision_claim_ids"] for item in observations] != [
        [],
        ["CL-003"],
        ["CL-003", "CL-005"],
        ["CL-003", "CL-005", "CL-006"],
        ["CL-003", "CL-005", "CL-006", "CL-007"],
    ]:
        raise ValueError("The review-time claim sequence differs")
    if [item["CQ-02_answer"] for item in observations] != [
        [], [], [], [REVISION], [REVISION]
    ]:
        raise ValueError("CQ-02 no longer changes at the expected review time")
    if [item["CL-004_review_state"] for item in observations] != [
        "candidate", "candidate", "rejected", "rejected", "rejected"
    ]:
        raise ValueError("The rejected candidate's timeline differs")
    if [item["approvedAt_claim_published"] for item in observations] != [
        False, False, False, False, True
    ]:
        raise ValueError("The approval-date claim's publication time differs")

    return {
        "synthetic": True,
        "main_files_changed": False,
        "candidate_ingestion_time_recorded": False,
        "database_system_time_recorded": False,
        "review_decision_time_recorded": True,
        "source_reported_effective_from": "2026-03-01",
        "source_reported_approved_on": "2026-02-27",
        "observations": observations,
        "boundary": "The query runs on an authored baseline with source-managed fields replaced by claims approved at each review time. This is not database transaction time, candidate ingestion time, or proof of real-world approval. CQ-02 requires reviewed applicability, status, and effectiveFrom, but does not require the separate approvedAt claim.",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare with the saved teaching result")
    parser.add_argument("--write", action="store_true", help="save the verified teaching result")
    args = parser.parse_args()
    if args.check and args.write:
        parser.error("--check and --write are mutually exclusive")

    result = report()
    if args.check and result != json.loads(SAVED.read_text(encoding="utf-8")):
        raise SystemExit("Review timeline differs from the saved result")
    output = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.write:
        temporary = SAVED.with_suffix(".json.tmp")
        temporary.write_text(output, encoding="utf-8")
        temporary.replace(SAVED)
    print(output, end="")


if __name__ == "__main__":
    main()
