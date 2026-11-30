"""Show that source anchoring and ID substring checks do not understand negation.

Both tiny source documents are generated in a temporary directory. The
preloaded review decision is deliberately wrong in the negated case.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from rdflib import Namespace

from verify_ingest import approved_claims, claim_graph, parse_time, verify_sources


HERE = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[3]
OUTPUT = HERE / "negated-source-results.json"
OB = Namespace("https://example.org/ontology-book/")
MAIN_FILES = (HERE / "claims.json", HERE / "accepted-facts.ttl", HERE / "provenance.ttl")


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run_case(directory: Path, name: str, source_line: str) -> dict:
    source_root = directory / name
    source_root.mkdir()
    source_file = source_root / "procedure.txt"
    source_file.write_text(
        "规程修订版：PROC-07@r2\n" + source_line + "\n", encoding="utf-8"
    )
    source = {
        "id": f"TEMP-{name}",
        "file": source_file.name,
        "sha256": digest(source_file),
        "format": "text",
    }
    claim = {
        "id": f"TEMP-{name}",
        "subject": "PROC-07@r2",
        "predicate": "appliesToAsset",
        "object": "EQ-18",
        "source_version": source["id"],
        "locator": {"line": 2, "quote": source_line},
        "decisions": [{
            "at": "2026-03-05T09:12:00Z",
            "state": "approved",
            "reviewer": "作者预置的教学审核员",
            "reason": "教学反例：只核对对象 ID，未理解否定词",
        }],
    }
    verify_sources([source], [claim], source_root=source_root)
    approved = approved_claims([claim], parse_time("2026-03-05T09:13:00Z"))
    graph = claim_graph(approved)
    target = (OB["PROC-07@r2"], OB.appliesToAsset, OB["EQ-18"])
    return {
        "source_line": source_line,
        "source_anchor_check_passed": True,
        "preloaded_review_state": "approved",
        "positive_triple_published": target in graph,
        "published_triple_count": len(graph),
    }


def report() -> dict:
    before = {path.name: digest(path) for path in MAIN_FILES}
    with TemporaryDirectory(prefix="ontology-book-negation-") as temporary:
        directory = Path(temporary)
        positive = run_case(directory, "positive", "适用设备：EQ-18。")
        negated = run_case(directory, "negated", "不适用设备：EQ-18。")
    result = {
        "synthetic": True,
        "positive_source": positive,
        "negated_source": negated,
        "both_published_with_preloaded_approval": (
            positive["positive_triple_published"]
            and negated["positive_triple_published"]
        ),
        "semantic_review_performed_by_script": False,
        "main_case_unchanged": before == {path.name: digest(path) for path in MAIN_FILES},
    }
    if (
        not result["both_published_with_preloaded_approval"]
        or positive["published_triple_count"] != 1
        or negated["published_triple_count"] != 1
        or not result["main_case_unchanged"]
    ):
        raise AssertionError("The isolated negation contrast changed")
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare with saved result")
    parser.add_argument("--write", action="store_true", help="save the reviewed result")
    args = parser.parse_args()
    if args.check and args.write:
        parser.error("--check and --write are mutually exclusive")
    result = report()
    if args.check:
        saved = json.loads(OUTPUT.read_text(encoding="utf-8"))
        if saved != result:
            raise SystemExit("Negated-source result differs from saved report")
    output = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.write:
        OUTPUT.write_text(output, encoding="utf-8")
    print(output, end="")


if __name__ == "__main__":
    main()
