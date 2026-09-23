"""Compare effective-time answers on three dates in the synthetic case.

This is plain JSON filtering. It does not reconstruct what a source system
knew on each date, because the sample has no record-time history.
"""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path

from answer_baseline import effective_procedures


def main() -> None:
    records = json.loads(Path(__file__).with_name("records.json").read_text(encoding="utf-8"))
    answers = {
        day.isoformat(): effective_procedures(records, "EQ-17", day)
        for day in (date(2026, 2, 28), date(2026, 3, 1), date(2026, 3, 5))
    }
    print(json.dumps(answers, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
