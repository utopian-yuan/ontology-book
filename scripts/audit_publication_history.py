"""Summarize publication risks in Git history, index and worktree without printing matches.

This heuristic is a pre-publication aid, not a rights review or a complete
secret scanner. Re-run it on the intended release state before a public push.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
from collections import defaultdict
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parent.parent
BOOK_PDF = "ontology-book.pdf"
# Only unpack reviewed binaries. Keep the exact versions here so the audit
# still works for old commits. Unknown archives continue to need review.
REVIEWED_ARCHIVES = {
    "5ef5a399a6b17ba3b63503644f0ace4dc8f80a42865e6afa78e6e1b40d447a0b": "OE39-20261226-01.zip",
    "e9f65e15a260b7c3ae72635f1438c552a23158d717dad26158bfafe8953d56c9": "LB-B.xlsx",
    "5c314e21e2c41c01adcc2c8bf6eecc39da8ec3a1b52001a4611f0e66896a8c7d": "BPLUS-20261221-01.zip",
    "84f124cc8c5fbea55934890ff9550bb49b5727ea0cea8a924e2dca23fa0f77e0": "09-试点投入与回收期.xlsx",
}
# Only the reviewed synthetic proof samples may enter the PDF reader.
REVIEWED_SAMPLES = {
    "4072fd073f3ba0916362b3cad706eeda21cb30293d4a2abe23a6a6b7941c3035": "BC-E.pdf",
    "d903be95e711dbe27537101b0dc1ef0ded6de44bce030f0d847dc3a7c2d66916": "HT-C.pdf",
    "11e80784a1834d4131173f37c7cff8f65023a5daec731de888544e834596f225": "LB-B.pdf",
    "e06e52213843d2fe593c8b56543b9ebe7236d6cd92ecc3a36a512cae6c8a60ae": "YS-B.pdf",
    "3b0c81601f0d191bf5c32814b2d9c3543d9cc93a884112d5781a8874ee039603": "Z1.pdf",
}
# Both bitmaps were checked visually and match a 288 dpi rendering of
# LB-B.pdf byte for byte. Its text layer and the OCR outputs are scanned.
REVIEWED_PAGE_IMAGES = {
    "05cc1416186e5000fb330a08fbcb75751ed5c9d2593c16cbd8c0419d75c7c46d": "LB-B-1.png",
    "5ea5ad6dbc3813d66f5e999f4140824616af7a737b32088333bc09656cefc77f": "LB-B-2.png",
}
MAX_TEXT_BLOB_BYTES = 2_000_000
REVIEWED_KIT_BYTES = 2_590_378

PRIVATE_SUFFIXES = {".doc", ".docm", ".docx", ".dotm", ".dotx", ".key", ".p12", ".pem", ".pfx"}
GENERATED_PARTS = {".venv", "__pycache__", "dist", "site"}
LOCAL_RUN_PREFIX = ("examples", "04-applications", "ch18-rag", "runs")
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
ZHIHU_QUESTION_URL = re.compile(
    rb"https://www\.zhihu\.com/question/(\d{11})/answer/\d+(?!\d)"
)


def git(*args: str, input_bytes: bytes | None = None) -> bytes:
    return subprocess.check_output(["git", "-C", str(ROOT), *args], input=input_bytes)


def flagged_path(name: str) -> bool:
    path = Path(name)
    return (
        path.suffix.lower() in PRIVATE_SUFFIXES
        or path.name == ".env"
        or path.name.startswith(".env.")
        or any(part in GENERATED_PARTS for part in path.parts)
        or path.parts[:4] == LOCAL_RUN_PREFIX
    )


def reachable_objects() -> list[str]:
    # Only the object ID is needed; file paths can contain unusual characters.
    return [
        line.split(b" ", 1)[0].decode("ascii")
        for line in git("rev-list", "--objects", "--all").splitlines()
        if re.fullmatch(rb"(?:[0-9a-f]{40}|[0-9a-f]{64})", line.split(b" ", 1)[0])
    ]


def indexed_blobs(*paths: str) -> list[str]:
    raw = git("ls-files", "-s", "-z", "--", *paths)
    return sorted({
        entry.partition(b"\t")[0].split(b" ")[1].decode("ascii")
        for entry in raw.split(b"\0") if entry
    })


def tracked_paths() -> list[str]:
    return [os.fsdecode(item) for item in git("ls-files", "-z").split(b"\0") if item]


def scan_member(archive: ZipFile, name: str) -> bytes:
    data = archive.read(name)
    if name.endswith("/edition.json"):
        # A run of digits in a SHA-256 field can resemble a mobile number.
        # Only substitute the actual, recomputed digest of this kit member.
        root = name.removesuffix("edition.json")
        manifest = json.loads(data)
        for path, info in manifest["files"].items():
            digest = sha256(archive.read(root + path)).hexdigest()
            if info["sha256"] != digest:
                raise ValueError(f"Review the digest of {path} in {name}")
            info["sha256"] = "verified"
        return json.dumps(manifest, ensure_ascii=False).encode()
    return reviewed_text(data)


def reviewed_text(data: bytes) -> bytes:
    """Scan filenames and contents, including the workbook inside the reader kit."""
    digest = sha256(data).hexdigest()
    if digest in REVIEWED_SAMPLES:
        return published_pdf_text(data)
    if digest in REVIEWED_PAGE_IMAGES:
        # Never suppress an unreviewed binary, even if its name is familiar.
        return REVIEWED_PAGE_IMAGES[digest].encode()
    if not data.startswith(b"PK\x03\x04") or digest not in REVIEWED_ARCHIVES:
        return data
    with ZipFile(BytesIO(data)) as archive:
        return b"\n".join(
            entry.filename.encode() + b"\n" + scan_member(archive, entry.filename)
            for entry in archive.infolist()
        )


def published_pdf_text(data: bytes) -> bytes:
    if not data.startswith(b"%PDF-"):
        raise ValueError(f"{BOOK_PDF} is not a PDF")
    with TemporaryDirectory() as directory:
        path = Path(directory) / BOOK_PDF
        path.write_bytes(data)
        attachments = subprocess.check_output(["pdfdetach", "-list", path], text=True).splitlines()
        extra = b""
        if len(attachments) == 2 and attachments[0].split()[0] == "1":
            target = Path(directory) / "attachment.zip"
            subprocess.run(["pdfdetach", "-save", "1", "-o", target, path], check=True)
            bundle = target.read_bytes()
            name = REVIEWED_ARCHIVES.get(sha256(bundle).hexdigest(), "")
            if not name.endswith(".zip") or attachments[1].strip() != "1: " + name:
                raise ValueError(f"Review the attachment in {BOOK_PDF}")
            extra = reviewed_text(bundle)
        elif attachments != ["0 embedded files"]:
            raise ValueError(f"Review embedded files in {BOOK_PDF}")
        text = subprocess.check_output(["pdftotext", "-enc", "UTF-8", path, "-"])
    if not text.strip():
        raise ValueError(f"No text to audit in {BOOK_PDF}")
    return text + b"\n" + extra


def content_hits(data: bytes) -> tuple[list[str], int]:
    # A Zhihu question route contains a platform-generated 11-digit ID. Suppress
    # only that URL path segment; a phone-like number elsewhere still flags.
    known_id_spans = {match.span(1) for match in ZHIHU_QUESTION_URL.finditer(data)}
    labels = []
    recognized_ids = 0
    for label, pattern in CONTENT_PATTERNS.items():
        matches = list(pattern.finditer(data))
        if label == "cn_mobile":
            recognized_ids += sum(match.span() in known_id_spans for match in matches)
            matches = [match for match in matches if match.span() not in known_id_spans]
        if matches:
            labels.append(label)
    return labels, recognized_ids


def report() -> dict:
    head = git("rev-parse", "--short", "HEAD").decode().strip()
    raw_paths = git("log", "--all", "--format=", "--name-only", "-z")
    paths = [os.fsdecode(item) for item in raw_paths.split(b"\0") if item]
    path_flags = sorted({name for name in paths if flagged_path(name)})

    history_object_ids = set(reachable_objects())
    index_object_ids = set(indexed_blobs())
    pdf_object_ids = set(indexed_blobs(BOOK_PDF))
    for entry in git("rev-list", "--objects", "--all", "--", BOOK_PDF).splitlines():
        oid, _, path = entry.partition(b" ")
        if path == os.fsencode(BOOK_PDF):
            pdf_object_ids.add(oid.decode("ascii"))
    object_ids = sorted(history_object_ids | index_object_ids)
    metadata = git(
        "cat-file", "--batch-check=%(objectname) %(objecttype) %(objectsize)",
        input_bytes=("\n".join(object_ids) + "\n").encode("ascii"),
    ).decode().splitlines()
    text_count = binary_count = large_count = 0
    hits: dict[str, list[str]] = defaultdict(list)
    recognized_url_ids: list[str] = []
    for line in metadata:
        oid, kind, size_text = line.split()
        if kind != "blob":
            continue
        size = int(size_text)
        if size > MAX_TEXT_BLOB_BYTES and size != REVIEWED_KIT_BYTES and oid not in pdf_object_ids:
            large_count += 1
            continue
        data = git("cat-file", "blob", oid)
        if (size > MAX_TEXT_BLOB_BYTES and oid not in pdf_object_ids
                and sha256(data).hexdigest() not in REVIEWED_ARCHIVES):
            large_count += 1
            continue
        data = published_pdf_text(data) if oid in pdf_object_ids else reviewed_text(data)
        if b"\0" in data:
            binary_count += 1
            continue
        text_count += 1
        labels, recognized_count = content_hits(data)
        for label in labels:
            hits[label].append(oid[:10])
        if recognized_count:
            recognized_url_ids.append(oid[:10])

    worktree_hits: dict[str, list[str]] = defaultdict(list)
    worktree_recognized_urls: list[str] = []
    worktree_skipped: list[str] = []
    worktree_scanned = 0
    for name in tracked_paths():
        path = ROOT / name
        if (not path.is_file() or path.is_symlink()
                or (name != BOOK_PDF and path.stat().st_size > MAX_TEXT_BLOB_BYTES
                    and path.stat().st_size != REVIEWED_KIT_BYTES)):
            worktree_skipped.append(name)
            continue
        data = path.read_bytes()
        if (name != BOOK_PDF and len(data) > MAX_TEXT_BLOB_BYTES
                and sha256(data).hexdigest() not in REVIEWED_ARCHIVES):
            worktree_skipped.append(name)
            continue
        data = published_pdf_text(data) if name == BOOK_PDF else reviewed_text(data)
        if b"\0" in data:
            worktree_skipped.append(name)
            continue
        worktree_scanned += 1
        labels, recognized_count = content_hits(data)
        for label in labels:
            worktree_hits[label].append(name)
        if recognized_count:
            worktree_recognized_urls.append(name)

    return {
        "head": head,
        "shallow_history": git("rev-parse", "--is-shallow-repository").strip() == b"true",
        "reachable_commits": int(git("rev-list", "--all", "--count")),
        "history_path_records": len(paths),
        "flagged_history_paths": path_flags,
        "indexed_blobs_included": len(index_object_ids),
        "published_pdf_versions_scanned": len(pdf_object_ids),
        "text_blobs_scanned": text_count,
        "binary_blobs_skipped": binary_count,
        "large_blobs_skipped": large_count,
        "content_pattern_hits_by_object": dict(hits),
        "recognized_zhihu_question_ids_by_object": sorted(recognized_url_ids),
        "worktree_text_files_scanned": worktree_scanned,
        "worktree_files_skipped": worktree_skipped,
        "content_pattern_hits_by_worktree_path": dict(worktree_hits),
        "recognized_zhihu_question_ids_by_worktree_path": sorted(worktree_recognized_urls),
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
        or result["content_pattern_hits_by_worktree_path"]
        or result["binary_blobs_skipped"]
        or result["large_blobs_skipped"]
        or result["worktree_files_skipped"]
    ):
        raise SystemExit("Publication history needs manual review")


if __name__ == "__main__":
    main()
