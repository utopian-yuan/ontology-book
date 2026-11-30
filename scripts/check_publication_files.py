"""Reject private and generated files before publishing the Chinese book.

This checks tracked paths only. It is not a secret scanner for file contents or
Git history; those require a separate review before the first public push.
"""

from __future__ import annotations

import os
from pathlib import Path
import subprocess


ROOT = Path(__file__).resolve().parent.parent
PRIVATE_SUFFIXES = {".doc", ".docm", ".docx", ".dotm", ".dotx", ".key", ".p12", ".pem", ".pfx"}
GENERATED_PARTS = {".venv", "__pycache__", "dist", "site"}
LOCAL_RUN_PREFIX = ("examples", "04-applications", "ch18-rag", "runs")


def rejection_reason(relative_path: str) -> str | None:
    path = Path(relative_path)
    if path.suffix.lower() in PRIVATE_SUFFIXES:
        return "private source or credential file type"
    if path.name == ".env" or path.name.startswith(".env."):
        return "environment file"
    if any(part in GENERATED_PARTS for part in path.parts):
        return "generated or local environment directory"
    if path.parts[:4] == LOCAL_RUN_PREFIX:
        return "local experiment output"
    if (ROOT / path).is_symlink():
        return "symlink needs explicit publication review"
    return None


def main() -> None:
    # -z returns the real filename bytes. Without it, Git quotes non-ASCII
    # paths by default, and a Chinese .docx can evade a suffix check.
    raw = subprocess.check_output(["git", "-C", str(ROOT), "ls-files", "-z"])
    tracked = [os.fsdecode(item) for item in raw.split(b"\0") if item]
    rejected = [(name, reason) for name in tracked if (reason := rejection_reason(name))]
    if rejected:
        details = "\n".join(f"- {name}: {reason}" for name, reason in rejected)
        raise SystemExit(f"Private or generated files must not be published:\n{details}")
    print(f"Publication path check passed: {len(tracked)} tracked files")


if __name__ == "__main__":
    main()
