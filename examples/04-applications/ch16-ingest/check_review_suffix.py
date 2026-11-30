"""Check full review-ledger validity while answering historical snapshots."""

from __future__ import annotations

import argparse
import hashlib
import json
from copy import deepcopy
from pathlib import Path

from verify_ingest import approved_claims, parse_time, read_fixture, state_as_of, verify_sources


HERE = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[3]
OUTPUT = HERE / "review-suffix-results.json"
MAIN_FILES = (HERE / "claims.json", HERE / "accepted-facts.ttl", HERE / "provenance.ttl")
CURRENT = parse_time("2026-03-05T10:00:00Z")
LATER = parse_time("2026-03-06T10:00:00Z")


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def with_decisions(claims: list[dict], *extra: dict) -> tuple[list[dict], dict]:
    changed = deepcopy(claims)
    claim = next(item for item in changed if item["id"] == "CL-002")
    claim["decisions"].extend(extra)
    return changed, claim


def decision(at: str, state: str, reviewer: str = "教学审核员乙") -> dict:
    return {
        "at": at,
        "state": state,
        "reviewer": reviewer,
        "reason": "只在内存中检验审核序列完整性",
    }


def report() -> dict:
    before = {path.name: digest(path) for path in MAIN_FILES}
    sources, claims = read_fixture()
    verify_sources(sources, claims)
    original_ids = sorted(item["id"] for item in approved_claims(claims, CURRENT))

    future_retraction = decision("2026-03-06T09:00:00Z", "retracted")
    valid_claims, valid_claim = with_decisions(claims, future_retraction)
    valid_states = {
        "current": state_as_of(valid_claim, CURRENT),
        "after_retraction": state_as_of(valid_claim, LATER),
    }
    if valid_states != {"current": "approved", "after_retraction": "retracted"}:
        raise AssertionError("Valid future retraction changed historical snapshot semantics")
    if (
        sorted(item["id"] for item in approved_claims(valid_claims, CURRENT)) != original_ids
        or "CL-002" in {item["id"] for item in approved_claims(valid_claims, LATER)}
    ):
        raise AssertionError("Historical and later publication views disagree")

    invalid_tails = (
        ("reapprove_after_retraction", decision("2026-03-07T09:00:00Z", "approved")),
        ("out_of_order", decision("2026-03-06T08:00:00Z", "approved")),
        ("missing_reviewer", decision("2026-03-07T09:00:00Z", "approved", reviewer="")),
    )
    rejected = []
    for name, second in invalid_tails:
        changed, _ = with_decisions(claims, future_retraction, second)
        try:
            approved_claims(changed, CURRENT)
        except ValueError as error:
            rejected.append({"case": name, "reason": str(error)})
        else:
            raise AssertionError(f"Invalid future review suffix escaped validation: {name}")

    result = {
        "synthetic": True,
        "baseline_current_approved_claim_ids": original_ids,
        "valid_future_retraction_states": valid_states,
        "invalid_future_suffixes_rejected_at_current_snapshot": rejected,
        "saved_inputs_changed": before != {path.name: digest(path) for path in MAIN_FILES},
    }
    if result["saved_inputs_changed"]:
        raise AssertionError("Review-suffix contrast changed saved inputs")
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare with saved result")
    parser.add_argument("--write", action="store_true", help="save the reviewed result")
    args = parser.parse_args()
    if args.check and args.write:
        parser.error("--check and --write are mutually exclusive")
    result = report()
    if args.check:
        saved = json.loads(OUTPUT.read_text(encoding="utf-8"))
        if saved != result:
            raise SystemExit("Review-suffix result differs from saved report")
    output = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.write:
        OUTPUT.write_text(output, encoding="utf-8")
    print(output, end="")


if __name__ == "__main__":
    main()
