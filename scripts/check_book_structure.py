"""Check book/example manifests, outline headings, syntax, JSON, and local links."""

from __future__ import annotations

import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "examples"))
from verify_all import check_book_files  # noqa: E402


def main() -> None:
    print(json.dumps(check_book_files(), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
