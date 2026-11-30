"""Check whether the CQ-02 JSON baseline reacts to changed question inputs.

All records are synthetic. The status counterfactual changes an in-memory copy;
the published teaching snapshot is never rewritten.
"""

from __future__ import annotations

import argparse
import json
from copy import deepcopy
from datetime import date
from pathlib import Path

from answer_baseline import effective_procedures


HERE = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[3]
SAVED = HERE / "cq02-sensitivity-results.json"
QUERY_DATE = date(2026, 3, 5)
EARLIER_DATE = date(2026, 2, 28)


def check() -> dict:
    records = json.loads((HERE / "records.json").read_text(encoding="utf-8"))
    draft_counterfactual = deepcopy(records)
    r2 = next(
        revision
        for revision in draft_counterfactual["document_revisions"]
        if revision["id"] == "PROC-07@r2"
    )
    if r2["status"] != "approved":
        raise AssertionError("The original r2 must be approved")
    r2["status"] = "draft"

    actual = {
        "original_EQ-17": effective_procedures(records, "EQ-17", QUERY_DATE),
        "earlier_date_EQ-17": effective_procedures(records, "EQ-17", EARLIER_DATE),
        "other_asset_EQ-18": effective_procedures(records, "EQ-18", QUERY_DATE),
        "r2_draft_in_memory_EQ-17": effective_procedures(
            draft_counterfactual, "EQ-17", QUERY_DATE
        ),
    }
    expected = {
        "original_EQ-17": ["PROC-07@r2"],
        "earlier_date_EQ-17": ["PROC-07@r1"],
        "other_asset_EQ-18": [],
        "r2_draft_in_memory_EQ-17": [],
    }
    if actual != expected:
        raise AssertionError(f"CQ-02 input sensitivity differs: {actual!r}")

    fixed_answer = ["PROC-07@r2"]
    fixed_answer_passes = {
        scenario: fixed_answer == answer for scenario, answer in expected.items()
    }
    if fixed_answer_passes != {
        "original_EQ-17": True,
        "earlier_date_EQ-17": False,
        "other_asset_EQ-18": False,
        "r2_draft_in_memory_EQ-17": False,
    }:
        raise AssertionError("The fixed-answer contrast no longer distinguishes the cases")

    empty_answer_passes = {
        scenario: [] == answer for scenario, answer in expected.items()
    }
    if empty_answer_passes != {
        "original_EQ-17": False,
        "earlier_date_EQ-17": False,
        "other_asset_EQ-18": True,
        "r2_draft_in_memory_EQ-17": True,
    }:
        raise AssertionError("The empty-answer contrast no longer distinguishes the cases")

    return {
        "synthetic": True,
        "question_on": QUERY_DATE.isoformat(),
        "earlier_question_on": EARLIER_DATE.isoformat(),
        "actual_answers": actual,
        "fixed_r2_answer_passes": fixed_answer_passes,
        "fixed_empty_answer_passes": empty_answer_passes,
        "changed_record": "Only r2.status becomes draft in an in-memory copy",
        "saved_snapshot_changed": False,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare with saved result")
    parser.add_argument("--write", action="store_true", help="save the checked result")
    args = parser.parse_args()
    if args.check and args.write:
        parser.error("--check and --write are mutually exclusive")

    result = check()
    if args.check and result != json.loads(SAVED.read_text(encoding="utf-8")):
        raise SystemExit("CQ-02 sensitivity differs from the saved result")
    output = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.write:
        temporary = SAVED.with_suffix(".json.tmp")
        temporary.write_text(output, encoding="utf-8")
        temporary.replace(SAVED)
    print(output, end="")


if __name__ == "__main__":
    main()
