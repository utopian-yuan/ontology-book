"""Reject false CSV and text source anchors without changing saved fixtures."""

from __future__ import annotations

import argparse
import hashlib
import json
from copy import deepcopy
from pathlib import Path

from verify_ingest import read_fixture, verify_sources


HERE = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[3]
OUTPUT = HERE / "locator-bounds-results.json"
MAIN_FILES = (HERE / "claims.json", HERE / "accepted-facts.ttl", HERE / "provenance.ttl")


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def report() -> dict:
    before = {path.name: digest(path) for path in MAIN_FILES}
    sources, claims = read_fixture()
    verify_sources(sources, claims)

    original = {claim["id"]: claim["locator"] for claim in claims}
    cases = (
        ("csv_header_row", "CL-002", {"row": 1}),
        ("csv_zero_row", "CL-002", {"row": 0}),
        ("csv_past_last_row", "CL-002", {"row": 3}),
        ("csv_boolean_row", "CL-002", {"row": True}),
        ("text_zero_line", "CL-007", {"line": 0, "quote": original["CL-007"]["quote"]}),
        ("text_negative_line", "CL-007", {"line": -1, "quote": original["CL-007"]["quote"]}),
        ("text_past_last_line", "CL-007", {"line": 7, "quote": original["CL-007"]["quote"]}),
        ("text_boolean_line", "CL-007", {"line": True, "quote": original["CL-007"]["quote"]}),
    )
    rejected = []
    for name, claim_id, locator in cases:
        changed = deepcopy(claims)
        next(claim for claim in changed if claim["id"] == claim_id)["locator"] = locator
        try:
            verify_sources(sources, changed)
        except ValueError as error:
            rejected.append({"case": name, "claim_id": claim_id, "reason": str(error)})
        else:
            raise AssertionError(f"False source anchor passed: {name}")

    result = {
        "synthetic": True,
        "baseline_valid": True,
        "valid_locators": {"CL-002": original["CL-002"], "CL-007": original["CL-007"]},
        "negative_index_alias_if_unchecked": {"csv_row_1": -1, "text_line_0": -1},
        "invalid_locators_rejected": rejected,
        "saved_inputs_changed": before != {path.name: digest(path) for path in MAIN_FILES},
    }
    if result["saved_inputs_changed"]:
        raise AssertionError("Source-anchor counterfactual changed saved inputs")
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
            raise SystemExit("Locator-bound result differs from saved report")
    output = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.write:
        OUTPUT.write_text(output, encoding="utf-8")
    print(output, end="")


if __name__ == "__main__":
    main()
