"""Summarize publication risks in Git-reachable history without printing matches.

This heuristic is a pre-publication aid, not a rights review or a complete
secret scanner. Run it on the full local history before a first public push.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
from collections import defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
MAX_TEXT_BLOB_BYTES = 2_000_000
PRIVATE_SUFFIXES = {".doc", ".docm", ".docx", ".dotm", ".dotx", ".key", ".p12", ".pem", ".pfx"}
GENERATED_PARTS = {".venv", "__pycache__", "dist", "site"}
LOCAL_RUN_PREFIX = ("examples", "retrieval", "runs")
CONTENT_PATTERNS = {
    "email": re.compile(rb"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.I),
    "cn_mobile": re.compile(rb"(?<!\d)1[3-9]\d{9}(?!\d)"),
    "credential_assignment": re.compile(
        rb"(?i)\b(?:api[_-]?key|client[_-]?secret|password|access[_-]?token|private[_-]?key)\b"
        rb"\s*[:=]\s*['\"]?[A-Za-z0-9_./+=-]{8,}"
    ),
    "private_key_block": re.compile(rb"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    "github_token": re.compile(rb"\b(?:ghp_|gho_|ghu_|ghs_|github_pat_)[A-Za-z0-9_]{20,}\b"),
}


def git(*args: str, input_bytes: bytes | None = None) -> bytes:
    return subprocess.check_output(["git", "-C", str(ROOT), *args], input=input_bytes)


def flagged_path(name: str) -> bool:
    path = Path(name)
    return (
        path.suffix.lower() in PRIVATE_SUFFIXES
        or path.name == ".env"
        or path.name.startswith(".env.")
        or any(part in GENERATED_PARTS for part in path.parts)
        or path.parts[:3] == LOCAL_RUN_PREFIX
    )


def reachable_objects() -> list[str]:
    # Only the object ID is needed; file paths can contain unusual characters.
    return [
        line.split(b" ", 1)[0].decode("ascii")
        for line in git("rev-list", "--objects", "--all").splitlines()
        if re.fullmatch(rb"(?:[0-9a-f]{40}|[0-9a-f]{64})", line.split(b" ", 1)[0])
    ]


def report() -> dict:
    head = git("rev-parse", "--short", "HEAD").decode().strip()
    raw_paths = git("log", "--all", "--format=", "--name-only", "-z")
    paths = [os.fsdecode(item) for item in raw_paths.split(b"\0") if item]
    path_flags = sorted({name for name in paths if flagged_path(name)})

    object_ids = reachable_objects()
    metadata = git(
        "cat-file", "--batch-check=%(objectname) %(objecttype) %(objectsize)",
        input_bytes=("\n".join(object_ids) + "\n").encode("ascii"),
    ).decode().splitlines()
    text_count = binary_count = large_count = 0
    hits: dict[str, list[str]] = defaultdict(list)
    for line in metadata:
        oid, kind, size_text = line.split()
        if kind != "blob":
            continue
        size = int(size_text)
        if size > MAX_TEXT_BLOB_BYTES:
            large_count += 1
            continue
        data = git("cat-file", "blob", oid)
        if b"\0" in data:
            binary_count += 1
            continue
        text_count += 1
        for label, pattern in CONTENT_PATTERNS.items():
            if pattern.search(data):
                hits[label].append(oid[:10])

    return {
        "head": head,
        "shallow_history": git("rev-parse", "--is-shallow-repository").strip() == b"true",
        "reachable_commits": int(git("rev-list", "--all", "--count")),
        "history_path_records": len(paths),
        "flagged_history_paths": path_flags,
        "text_blobs_scanned": text_count,
        "binary_blobs_skipped": binary_count,
        "large_blobs_skipped": large_count,
        "content_pattern_hits_by_object": dict(hits),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="fail if any path, pattern, or skipped blob needs review")
    args = parser.parse_args()
    result = report()
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if args.check and (
        result["shallow_history"]
        or result["flagged_history_paths"]
        or result["content_pattern_hits_by_object"]
        or result["binary_blobs_skipped"]
        or result["large_blobs_skipped"]
    ):
        raise SystemExit("Publication history needs manual review")


if __name__ == "__main__":
    main()
