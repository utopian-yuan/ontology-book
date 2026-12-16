"""Recompute chapter 1, table 1-6 and figure 1-5 on independent copies."""

from __future__ import annotations

import argparse
import json
from copy import deepcopy
from datetime import date
from pathlib import Path

from answer_baseline import RECORDS_PATH, effective_procedures, revision_decision


HERE = Path(__file__).resolve().parent
SAVED = HERE / "revision-dates-results.json"
ASSET = "EQ-17"
HANDOVER = date(2026, 3, 1)
SNAPSHOT = date(2026, 3, 5)


def compare(records: dict) -> dict:
    """Only one field changes in each variant. Never edit the teaching data."""
    if records["snapshot_date"] != SNAPSHOT.isoformat():
        raise ValueError("The chapter uses the 2026-03-05 snapshot")

    def variant(revision: str, field: str, original: str | None, replacement: str) -> dict:
        copy = deepcopy(records)
        row, = (r for r in copy["document_revisions"] if r["id"] == f"PROC-07@{revision}")
        if row[field] != original:
            raise ValueError(f"Unexpected starting value for {revision}.{field}")
        row[field] = replacement
        return copy

    cases = {
        "原始记录": records,
        "r2 开始日改为 3 月 2 日": variant("r2", "effective_from", "2026-03-01", "2026-03-02"),
        "r1 截止日改为 3 月 2 日": variant("r1", "effective_until", "2026-03-01", "2026-03-02"),
    }
    result = {
        day.isoformat(): {label: effective_procedures(case, ASSET, day) for label, case in cases.items()}
        for day in (HANDOVER, SNAPSHOT)
    }
    draft = variant("r3", "effective_from", None, "2026-03-01")
    row = next(r for r in draft["document_revisions"] if r["id"] == "PROC-07@r3")
    result["3 月 5 日另查草稿，给 r3 补上 3 月 1 日的开始日"] = {
        "入选版本": effective_procedures(draft, ASSET, SNAPSHOT),
        "r3 排除原因": revision_decision(row, ASSET, SNAPSHOT)["exclusion_reasons"],
    }
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare with the chapter's expected results")
    result = compare(json.loads(RECORDS_PATH.read_text(encoding="utf-8")))
    if parser.parse_args().check and result != json.loads(SAVED.read_text(encoding="utf-8")):
        raise SystemExit("The date variants differ from chapter 1")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
