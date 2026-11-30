"""Check citation pointers in a synthetic corpus without judging claim support.

An existing chunk with an unchanged SHA-256 hash is only an intact pointer.
This script cannot decide whether its words support the cited claim.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from collections import Counter
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[3]


def report() -> dict:
    corpus = json.loads((HERE / "corpus.json").read_text(encoding="utf-8"))
    fixture = json.loads((HERE / "citation-cases.json").read_text(encoding="utf-8"))
    if corpus.get("synthetic") is not True or fixture.get("synthetic") is not True:
        raise ValueError("Citation examples must remain synthetic")
    chunks = {item["id"]: item for item in corpus["chunks"]}
    if len(chunks) != len(corpus["chunks"]):
        raise ValueError("Chunk IDs must be unique")
    cases = fixture["cases"]
    if len({item["id"] for item in cases}) != len(cases):
        raise ValueError("Citation case IDs must be unique")

    outcomes = []
    for case in cases:
        expected_hash = case["chunk_text_sha256"]
        if not re.fullmatch(r"[0-9a-f]{64}", expected_hash):
            raise ValueError(f"Invalid SHA-256 digest in {case['id']}")
        chunk = chunks.get(case["citation_id"])
        exists = chunk is not None
        hash_matches = (
            hashlib.sha256(chunk["text"].encode("utf-8")).hexdigest() == expected_hash
            if exists else None
        )
        marked_current = chunk["current"] if exists else None
        if not exists:
            status = "missing_id"
        elif not hash_matches:
            status = "changed_text"
        elif not marked_current:
            status = "marked_not_current"
        else:
            status = "valid_pointer_only"
        outcomes.append({
            "id": case["id"],
            "citation_id": case["citation_id"],
            "id_exists": exists,
            "text_hash_matches": hash_matches,
            "marked_current": marked_current,
            "mechanical_status": status,
        })
    return {
        "synthetic": True,
        "scope": "ID, current flag and UTF-8 chunk-text SHA-256 only; no claim-support or source-authenticity judgment",
        "cases": outcomes,
        "counts": dict(Counter(item["mechanical_status"] for item in outcomes)),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare with saved teaching report")
    args = parser.parse_args()
    result = report()
    if args.check:
        saved = json.loads((HERE / "citation-results.json").read_text(encoding="utf-8"))
        if result != saved:
            raise SystemExit("Citation pointer result differs from saved report")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
