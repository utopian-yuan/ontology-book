"""Build the fixed, offline reader kit from a reviewed Git file set."""
from __future__ import annotations

import argparse
from hashlib import sha256
import importlib.util
import json
import os
from pathlib import Path
import posixpath
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from check_publication_files import rejection_reason

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from verify_materials import EDITION, verify  # noqa: E402


# A published edition stays paired even as the online chapters receive errata.
# Frozen PDF/ZIP pairs verified against the source tree before subsequent revisions.
PUBLISHED = {
    # Upstream 1f5aca4, seven parts, before the separate practice volume.
    "OE39-20261226-01": (
        "626a4b0efc9c2e145cbeedccd11312b70ab1919c950ceb12024a5d0a78c3f425",
        "5ef5a399a6b17ba3b63503644f0ace4dc8f80a42865e6afa78e6e1b40d447a0b",
    ),
    "BPLUS-20261221-01": (
        "5929ee94ed7b3c60b9d35958ebb4b14e75dd55c63208504ae58d7bc06cd1fb36",
        "5c314e21e2c41c01adcc2c8bf6eecc39da8ec3a1b52001a4611f0e66896a8c7d",
    ),
}


SINGLE = {"lab.py", "先读我.md", "LICENSE", "requirements.txt", "verify_materials.py", "references/research-notes.md"}
ALLOWED = {".csv", ".json", ".md", ".py", ".rq", ".sql", ".svg", ".ttl", ".txt", ".xlsx"}
DATE = (2026, 12, 26, 0, 0, 0)


LAYOUT_SAMPLES = {
    "examples/bids/pages/" + name for name in (
        "BC-E.pdf", "HT-C.pdf", "LB-B.pdf", "YS-B.pdf", "Z1.pdf", "LB-B-1.png", "LB-B-2.png"
    )
}


def main_book_copy(name, data):
    """For future main-only archives, leave plain cross-references to the separate volume."""
    if name == "book/manifest.json":
        manifest = json.loads(data)
        manifest.pop("companion", None)
        return (json.dumps(manifest, ensure_ascii=False, indent=2) + "\n").encode()
    if not name.endswith(".md"):
        return data

    def reference(match):
        target = posixpath.normpath(posixpath.join(posixpath.dirname(name), match[2]))
        if target.startswith("book/practice/"):
            return match[1] + "（另见进阶读本）"
        return match[0]

    return re.sub(r"\[([^\]\n]+)\]\(([^)\n]+)\)", reference, data.decode()).encode()


def reader_files(paths):
    items = {}
    for source in sorted(paths):
        path = source.relative_to(ROOT)
        name = path.as_posix()
        # The separate companion is never part of a main-book archive.
        if path.parts[:2] == ("book", "practice"):
            continue
        if name not in SINGLE and path.parts[0] not in {"book", "examples"}:
            continue
        if (rejection_reason(name) or not source.is_file() or not source.resolve().is_relative_to(ROOT)
                or name not in SINGLE and source.suffix not in ALLOWED and name not in LAYOUT_SAMPLES):
            raise ValueError(f"Please review reader file {name}")
        items[name] = main_book_copy(name, source.read_bytes())
    if not SINGLE.issubset(items):
        raise ValueError(f"Missing reader files: {SINGLE - set(items)}")
    for name in ("先读我.md", "book/08-附录/E-实验环境与开源工程复现指南.md"):
        if EDITION.encode() not in items[name]:
            raise ValueError("Reader edition references differ")
    spec = importlib.util.spec_from_file_location("issue", ROOT / "examples/06-practice/feedback/issue.py")
    issue = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(issue)
    issue.check()
    for number, entries in issue.envelopes():
        for name, data in entries.items():
            items[f"分批试做/{number}/{name}"] = data
    if not LAYOUT_SAMPLES.issubset(items):
        raise ValueError("Incomplete synthetic layout samples")
    spec = importlib.util.spec_from_file_location("bid_issue", ROOT / "examples/bids/issue.py")
    bids = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bids)
    bids.check()
    for number, entries in bids.envelopes():
        for name, data in entries.items():
            items[f"投标试做/{number}/{name}"] = data
    files = {k: {"bytes": len(v), "sha256": sha256(v).hexdigest()} for k, v in sorted(items.items())}
    manifest = {"format": 1, "edition": EDITION, "count": len(files), "files": files}
    items["edition.json"] = (json.dumps(manifest, ensure_ascii=False, indent=2) + "\n").encode()
    return items


def build(out: Path, tracked=None) -> Path:
    # Online revisions may include a separate manuscript. Never reissue a
    # modified kit under the number printed in a frozen PDF.
    if EDITION in PUBLISHED and tracked is not None:
        raise ValueError("A source rebuild requires a new edition number")
    if EDITION in PUBLISHED:
        archive = ROOT / (EDITION + ".zip")
        data = archive.read_bytes()
        if sha256(data).hexdigest() != PUBLISHED[EDITION][1]:
            raise ValueError("Frozen reader kit differs from the reviewed archive")
        out.mkdir(parents=True, exist_ok=True)
        target = out / archive.name
        if target.resolve() != archive.resolve():
            target.write_bytes(data)
        return target
    if tracked is None:
        names = subprocess.check_output(["git", "-C", str(ROOT), "ls-files", "-z"])
        tracked = [ROOT / os.fsdecode(name) for name in names.split(b"\0") if name]
    contents = reader_files(tracked)
    out.mkdir(parents=True, exist_ok=True)
    target = out / (EDITION + ".zip")
    with TemporaryDirectory(dir=out) as temp:
        new = Path(temp) / target.name
        with ZipFile(new, "w") as archive:
            for name, value in sorted(contents.items()):
                info = ZipInfo(EDITION + "/" + name, DATE)
                info.create_system = 3
                info.external_attr = 0o100644 << 16
                archive.writestr(info, value, compress_type=ZIP_DEFLATED, compresslevel=9)
        with ZipFile(new) as archive:
            archive.extractall(temp)
        verify(Path(temp) / EDITION)
        new.replace(target)
    return target


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT / "dist")
    path = build(parser.parse_args().out)
    print(path.name, sha256(path.read_bytes()).hexdigest())
