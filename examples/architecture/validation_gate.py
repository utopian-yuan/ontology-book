"""Compare checking after an in-memory write with checking before publication.

This is a sequencing counterexample, not a persistent transaction, a Fuseki
deployment, or a test of concurrent updates. All records are synthetic.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from pyshacl import validate
from rdflib import Graph, Namespace, RDF


ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
ONTOLOGY = ROOT / "examples" / "ontology"
OUTPUT = HERE / "validation-gate-results.json"
OB = Namespace("https://example.org/ontology-book/")
SH = Namespace("http://www.w3.org/ns/shacl#")
BAD_TRIPLE = (OB["WO-BAD-TYPE"], OB.targetsAsset, OB["CMP-17"])
GOOD_TRIPLE = (OB["WO-BAD-MISSING"], OB.targetsAsset, OB["EQ-17"])


def copy_graph(source: Graph) -> Graph:
    result = Graph()
    result += source
    return result


def check(graph: Graph, shapes: Graph) -> dict:
    conforms, report, _ = validate(
        graph,
        shacl_graph=shapes,
        inference="none",
        advanced=False,
        abort_on_first=False,
    )
    results = list(report.subjects(RDF.type, SH.ValidationResult))
    return {
        "conforms": bool(conforms),
        "violation_count": len(results),
        "focus_nodes": sorted(str(report.value(result, SH.focusNode)).removeprefix(str(OB)) for result in results),
    }


def report() -> dict:
    base = Graph().parse(ONTOLOGY / "data.ttl", format="turtle")
    shapes = Graph().parse(ONTOLOGY / "shapes.ttl", format="turtle")
    invalid_addition = Graph().parse(ONTOLOGY / "fixtures" / "wrong-target-type.ttl", format="turtle")
    valid_addition = Graph().parse(ONTOLOGY / "fixtures" / "repaired-target.ttl", format="turtle")

    baseline = check(base, shapes)
    if baseline != {"conforms": True, "violation_count": 0, "focus_nodes": []}:
        raise AssertionError("The base graph changed or no longer conforms")

    # An independent check after mutation reports the error but does not undo it.
    written_first = copy_graph(base)
    written_first += invalid_addition
    after_write = check(written_first, shapes)
    if after_write != {"conforms": False, "violation_count": 1, "focus_nodes": ["WO-BAD-TYPE"]}:
        raise AssertionError("The invalid write must produce one expected SHACL result")
    if BAD_TRIPLE not in written_first:
        raise AssertionError("Post-write validation unexpectedly removed the bad record")

    # The candidate is checked in a separate graph; this models a publication
    # gate, not an atomic storage transaction or protection against other writers.
    current = copy_graph(base)
    invalid_candidate = copy_graph(current)
    invalid_candidate += invalid_addition
    rejected = check(invalid_candidate, shapes)
    if rejected != after_write:
        raise AssertionError("The same invalid candidate produced different SHACL results")
    if BAD_TRIPLE in current or set(current) != set(base):
        raise AssertionError("A rejected candidate changed the current graph")
    bad_record_published_after_rejection = BAD_TRIPLE in current
    current_unchanged_after_rejection = set(current) == set(base)

    valid_candidate = copy_graph(current)
    valid_candidate += valid_addition
    accepted = check(valid_candidate, shapes)
    if accepted != baseline or GOOD_TRIPLE not in valid_candidate:
        raise AssertionError("The repaired example should pass before publication")
    current = valid_candidate
    if GOOD_TRIPLE not in current or BAD_TRIPLE in current:
        raise AssertionError("The current teaching graph has the wrong published record")

    return {
        "synthetic": True,
        "validation_mode": "SHACL Core, no inference, in-memory graphs",
        "baseline": baseline,
        "write_then_check": {
            "validation": after_write,
            "bad_record_remains": BAD_TRIPLE in written_first,
        },
        "check_then_publish_bad": {
            "validation": rejected,
            "bad_record_published": bad_record_published_after_rejection,
            "current_unchanged_after_rejection": current_unchanged_after_rejection,
        },
        "check_then_publish_repaired": {
            "validation": accepted,
            "good_record_published": GOOD_TRIPLE in current,
        },
        "persistent_transaction_tested": False,
        "concurrent_writes_tested": False,
        "server_endpoint_tested": False,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare with the saved teaching result")
    parser.add_argument("--write", action="store_true", help="save the reviewed teaching result")
    args = parser.parse_args()
    if args.check and args.write:
        parser.error("--check and --write are mutually exclusive")
    result = report()
    if args.check:
        saved = json.loads(OUTPUT.read_text(encoding="utf-8"))
        if saved != result:
            raise SystemExit("Validation gate result differs from the saved teaching result")
    elif args.write:
        temporary = OUTPUT.with_suffix(".json.tmp")
        temporary.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        temporary.replace(OUTPUT)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
