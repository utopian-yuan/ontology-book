"""Check the repository download, the PDF attachment, the site and their sources."""
from __future__ import annotations

from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from build_materials import EDITION, ROOT, reader_files
from reading_layout import measure


def check_archive(archive: Path, items: dict[str, bytes]) -> None:
    """Compare members, allowing lossless compression to vary by platform."""
    with ZipFile(archive) as bundle:
        expected = {EDITION + "/" + name for name in items}
        actual = bundle.namelist()
        if len(set(actual)) != len(actual) or set(actual) != expected:
            raise ValueError(f"Unexpected, missing or duplicate reader files in {archive.name}")
        for name, content in items.items():
            entry = bundle.getinfo(EDITION + "/" + name)
            if entry.file_size != len(content) or bundle.read(entry) != content:
                raise ValueError(f"{archive.name} has stale content: {name}")


def main() -> None:
    site = ROOT / "site"
    pdf = ROOT / "ontology-book.pdf"
    kit = site / (EDITION + ".zip")
    if not kit.is_file() or not (site / pdf.name).is_file():
        raise ValueError("Build the local reading site before checking the reader edition")
    if pdf.read_bytes() != (site / pdf.name).read_bytes():
        raise ValueError("The site has a different book PDF")
    tracked = subprocess.check_output(["git", "-C", str(ROOT), "ls-files", "-z"])
    if os.fsencode(kit.name) not in tracked.split(b"\0"):
        raise ValueError(f"The reader download must be tracked: {kit.name}")
    download = (ROOT / kit.name).read_bytes()
    expected = reader_files(ROOT / os.fsdecode(path) for path in tracked.split(b"\0") if path)
    check_archive(kit, expected)
    attachments = subprocess.check_output(["pdfdetach", "-list", pdf], text=True).splitlines()
    if len(attachments) != 2 or attachments[-1].strip() != "1: " + kit.name:
        raise ValueError("Expected the single matching reader archive on the book PDF")
    with TemporaryDirectory() as tmp:
        embedded = Path(tmp) / kit.name
        subprocess.run(["pdfdetach", "-save", "1", "-o", embedded, pdf], check=True)
        if embedded.read_bytes() != download:
            raise ValueError("The repository download differs from the PDF attachment")
        check_archive(embedded, expected)
        sha = sha256(download).hexdigest()
    extracted = subprocess.check_output(["pdftotext", "-layout", "-enc", "UTF-8", pdf, "-"]).decode("utf-8")
    layout = measure(extracted)
    if len(layout["parts"]) != 6:
        raise ValueError("The current reader edition should include all six parts")
    pages = extracted.split("\f")
    if not pages[-1].strip():
        pages.pop()
    if EDITION not in pages[0] or "广州启明致远" not in pages[0].replace(" ", ""):
        raise ValueError("Review the cover and reader edition")
    for page, value in enumerate(pages[1:], 2):
        if not value.strip() or value.strip().splitlines()[-1].strip() != str(page):
            raise ValueError(f"Review printed page number {page}")
    print(json.dumps({
        "edition": EDITION,
        "pages": len(pages),
        # These counts guide a visual inspection, never a target page count.
        "first_five": layout["first_five"],
        "part_means": [part["mean"] for part in layout["parts"]],
        "kit_files": len(expected) - 1,
        "repository_zip_sha256": sha,
        "embedded_zip_sha256": sha,
        "site_zip_sha256": sha256(kit.read_bytes()).hexdigest(),
        "identical_members": True,
    }, indent=2))


if __name__ == "__main__":
    main()
