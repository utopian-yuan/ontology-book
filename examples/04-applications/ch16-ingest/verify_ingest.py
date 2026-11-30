"""Verify synthetic source anchors, review history, and published facts."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
from datetime import date, datetime
from pathlib import Path

from rdflib import Graph, Literal, Namespace, RDF, XSD


HERE = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[3]
SOURCES = HERE / "sources"
OUTPUT = HERE / "accepted-facts.ttl"
CANONICAL = ROOT / "examples" / "shared" / "ontology" / "data.ttl"
OB = Namespace("https://example.org/ontology-book/")
IRI_PREDICATES = {
    "targetsAsset", "appliesToAsset", "affectsAsset", "involvesComponent", "rdf:type"
}
DATE_PREDICATES = {"effectiveFrom", "approvedAt", "occurredOn"}
STRING_PREDICATES = {"status"}
ALLOWED_PREDICATES = IRI_PREDICATES | DATE_PREDICATES | STRING_PREDICATES
SINGLE_VALUE_PREDICATES = {"targetsAsset", "status", "effectiveFrom", "approvedAt", "occurredOn"}


def read_fixture() -> tuple[list[dict], list[dict]]:
    manifest = json.loads((HERE / "claims.json").read_text(encoding="utf-8"))
    if manifest.get("synthetic") is not True:
        raise ValueError("This teaching script accepts only synthetic source fixtures")
    sources = manifest["source_versions"]
    claims = manifest["claims"]
    if len({item["id"] for item in sources}) != len(sources):
        raise ValueError("Source version IDs must be unique")
    if len({item["id"] for item in claims}) != len(claims):
        raise ValueError("Claim IDs must be unique")
    return sources, claims


def verify_sources(sources: list[dict], claims: list[dict], source_root: Path = SOURCES) -> None:
    by_id = {item["id"]: item for item in sources}
    for source in sources:
        path = (source_root / source["file"]).resolve()
        if path.parent != source_root.resolve():
            raise ValueError("Source files must stay within the synthetic sources directory")
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        if digest != source["sha256"]:
            raise ValueError(f"Source content changed: {source['id']}")

    for claim in claims:
        if claim["predicate"] not in ALLOWED_PREDICATES:
            raise ValueError(f"Unreviewed predicate: {claim['predicate']}")
        source = by_id[claim["source_version"]]
        path = source_root / source["file"]
        locator = claim["locator"]
        if source["format"] == "csv":
            with path.open(newline="", encoding="utf-8") as handle:
                rows = list(csv.DictReader(handle))
            source_row = locator.get("row")
            if (
                set(locator) != {"row"}
                or type(source_row) is not int
                or not 2 <= source_row <= len(rows) + 1
            ):
                raise ValueError(f"CSV locator must identify an existing data row: {claim['id']}")
            row = rows[source_row - 2]
            if (
                claim["predicate"] != "targetsAsset"
                or row["work_order_id"] != claim["subject"]
                or row["asset_id"] != claim["object"]
            ):
                raise ValueError(f"Claim does not match CSV source row: {claim['id']}")
        elif source["format"] == "text":
            lines = path.read_text(encoding="utf-8").splitlines()
            source_line = locator.get("line")
            if (
                set(locator) != {"line", "quote"}
                or type(source_line) is not int
                or not 1 <= source_line <= len(lines)
                or not isinstance(locator["quote"], str)
            ):
                raise ValueError(f"Text locator must identify an existing line: {claim['id']}")
            line = lines[source_line - 1]
            if line != locator["quote"]:
                raise ValueError(f"Claim text anchor moved: {claim['id']}")
            if claim["subject"] not in "\n".join(lines):
                raise ValueError(f"Subject ID absent from source: {claim['id']}")
            if claim["predicate"] == "targetsAsset":
                raise ValueError(f"Unsupported document mapping: {claim['id']}")
        else:
            raise ValueError(f"Unknown source format: {source['format']}")


def parse_time(value: str) -> datetime:
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        raise ValueError(f"Decision time must include timezone: {value}")
    return parsed


def state_as_of(claim: dict, as_of: datetime) -> str:
    """Validate the full decision sequence, then return its state at ``as_of``."""
    history_state = "candidate"
    snapshot_state = "candidate"
    previous_time: datetime | None = None
    for decision in claim["decisions"]:
        at = parse_time(decision["at"])
        if previous_time is not None and at <= previous_time:
            raise ValueError(f"Decisions out of order: {claim['id']}")
        previous_time = at
        next_state = decision["state"]
        if not decision["reviewer"] or not decision["reason"]:
            raise ValueError(f"Review needs reviewer and reason: {claim['id']}")
        if (history_state, next_state) not in {
            ("candidate", "approved"),
            ("candidate", "rejected"),
            ("approved", "retracted"),
        }:
            raise ValueError(f"Invalid review transition: {claim['id']}")
        if at <= as_of:
            snapshot_state = next_state
        history_state = next_state
    return snapshot_state


def approved_claims(claims: list[dict], as_of: datetime) -> list[dict]:
    accepted = [claim for claim in claims if state_as_of(claim, as_of) == "approved"]
    by_key: dict[tuple[str, str], str] = {}
    for claim in accepted:
        if claim["predicate"] in SINGLE_VALUE_PREDICATES:
            key = (claim["subject"], claim["predicate"])
            prior = by_key.setdefault(key, claim["object"])
            if prior != claim["object"]:
                raise ValueError(f"Conflicting approved values for {key}")
        if "line" in claim["locator"]:
            if claim["object"] not in claim["locator"]["quote"]:
                raise ValueError(f"Approved text claim lacks object in source: {claim['id']}")
    return accepted


def claim_graph(claims: list[dict]) -> Graph:
    graph = Graph()
    graph.bind("ob", OB)
    for claim in claims:
        name = claim["predicate"]
        if name not in ALLOWED_PREDICATES:
            raise ValueError(f"Unsupported predicate: {name}")
        predicate = RDF.type if name == "rdf:type" else OB[name]
        if name in IRI_PREDICATES:
            obj = OB[claim["object"]]
        elif name in DATE_PREDICATES:
            date.fromisoformat(claim["object"])
            obj = Literal(claim["object"], datatype=XSD.date)
        else:
            obj = Literal(claim["object"])
        graph.add((OB[claim["subject"]], predicate, obj))
    return graph


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="check saved accepted-facts.ttl")
    args = parser.parse_args()
    sources, claims = read_fixture()
    verify_sources(sources, claims)
    expected = json.loads((HERE / "expected-snapshots.json").read_text(encoding="utf-8"))
    snapshots: dict[str, Graph] = {}
    for name, fixture in expected.items():
        accepted = approved_claims(claims, parse_time(fixture["as_of"]))
        actual_ids = sorted(claim["id"] for claim in accepted)
        if actual_ids != fixture["accepted_claim_ids"]:
            raise SystemExit(f"Accepted claim IDs differ at {name}: {actual_ids}")
        snapshots[name] = claim_graph(accepted)
        print(f"{name}: {', '.join(actual_ids)}")

    current = snapshots["current"]
    canonical = Graph().parse(CANONICAL, format="turtle")
    if not set(current).issubset(set(canonical)):
        raise SystemExit("Current reviewed claims disagree with the synthetic canonical fixture")
    if set(snapshots["early"]).issubset(set(canonical)):
        raise SystemExit("The early erroneous claim should be distinguishable from current data")

    if args.check:
        saved = Graph().parse(OUTPUT, format="turtle")
        if set(saved) != set(current):
            raise SystemExit("accepted-facts.ttl differs from reviewed current claims")
        print(f"Current published facts match reviewed claims: {len(current)} triples")
    else:
        OUTPUT.write_text(current.serialize(format="turtle").rstrip() + "\n", encoding="utf-8")
        print(f"Wrote {OUTPUT.name}: {len(current)} triples")


if __name__ == "__main__":
    main()
