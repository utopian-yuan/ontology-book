"""Assemble local Turtle modules and check their union against ontology.ttl.

These local file inclusions are not OWL owl:imports. The public example IRI is
illustrative, so this script deliberately does not dereference it.
"""

from __future__ import annotations

import argparse
from pathlib import Path

from rdflib import Graph, OWL


HERE = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[3]
MODULES = (
    "core.ttl",
    "equipment.ttl",
    "document.ttl",
    "workorder.ttl",
    "event.ttl",
)


def assemble() -> Graph:
    combined = Graph()
    seen: set[tuple] = set()
    for name in MODULES:
        module = Graph().parse(ROOT / "examples" / "shared" / "ontology" / "modules" / name, format="turtle")
        duplicated = seen.intersection(module)
        if duplicated:
            raise ValueError(f"{name} duplicates {len(duplicated)} existing triple(s)")
        seen.update(module)
        combined += module
    if any(combined.triples((None, OWL.imports, None))):
        raise ValueError("Local modules must not claim unimplemented OWL imports")
    return combined


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare against ontology.ttl")
    parser.add_argument("--write", action="store_true", help="regenerate ontology.ttl")
    args = parser.parse_args()
    if args.check == args.write:
        parser.error("select exactly one of --check and --write")

    combined = assemble()
    target = ROOT / "examples" / "shared" / "ontology" / "ontology.ttl"
    if args.write:
        target.write_text(combined.serialize(format="turtle").rstrip() + "\n", encoding="utf-8")
        print(f"Wrote ontology.ttl from five local modules: {len(combined)} triples")
        return

    published = Graph().parse(target, format="turtle")
    missing = set(combined) - set(published)
    extra = set(published) - set(combined)
    if missing or extra:
        raise SystemExit(
            f"Module union differs from ontology.ttl: {len(missing)} missing, {len(extra)} extra"
        )
    print(f"Five local modules match ontology.ttl: {len(combined)} triples")


if __name__ == "__main__":
    main()
