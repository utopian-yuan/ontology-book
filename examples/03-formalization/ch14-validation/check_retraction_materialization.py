"""Show why deleting a source triple from an OWL-RL closure leaves stale deductions.

All changes are confined to copies of the teaching graph. This is not an
incremental truth-maintenance implementation or a withdrawal of CL-002.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from owlrl import DeductiveClosure, OWLRL_Semantics
from rdflib import Graph, Namespace, OWL


HERE = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[3]
OB = Namespace("https://example.org/ontology-book/")
ASSERTED = (OB["WO-04"], OB.targetsAsset, OB["EQ-17"])
INFERRED = (OB["EQ-17"], OB.hasWorkOrder, OB["WO-04"])
INVERSE_AXIOM = (OB.targetsAsset, OWL.inverseOf, OB.hasWorkOrder)


def copy_graph(source: Graph) -> Graph:
    target = Graph()
    for triple in source:
        target.add(triple)
    return target


def expand(source: Graph) -> Graph:
    target = copy_graph(source)
    DeductiveClosure(OWLRL_Semantics).expand(target)
    return target


def presence(graph: Graph) -> dict[str, bool]:
    return {
        "WO-04_targets_EQ-17": ASSERTED in graph,
        "EQ-17_has_WO-04": INFERRED in graph,
    }


def evaluate() -> dict:
    inputs = (ROOT / "examples" / "shared" / "ontology" / "ontology.ttl", ROOT / "examples" / "shared" / "ontology" / "data.ttl")
    before = [hashlib.sha256(path.read_bytes()).hexdigest() for path in inputs]
    original = Graph().parse(ROOT / "examples" / "shared" / "ontology" / "ontology.ttl", format="turtle")
    original.parse(ROOT / "examples" / "shared" / "ontology" / "data.ttl", format="turtle")
    if INVERSE_AXIOM not in original or presence(original) != {
        "WO-04_targets_EQ-17": True,
        "EQ-17_has_WO-04": False,
    }:
        raise ValueError("The teaching source or inverse axiom has changed")

    materialized = expand(original)
    naive_delete = copy_graph(materialized)
    naive_delete.remove(ASSERTED)
    reexpanded_stale = expand(naive_delete)

    current_explicit = copy_graph(original)
    current_explicit.remove(ASSERTED)
    rebuilt_current = expand(current_explicit)

    independently_supported_explicit = copy_graph(current_explicit)
    independently_supported_explicit.add(INFERRED)
    rebuilt_with_independent_support = expand(independently_supported_explicit)

    result = {
        "original_explicit": presence(original),
        "materialized_before_retraction": presence(materialized),
        "delete_only_from_old_materialization": presence(naive_delete),
        "expand_old_materialization_again": presence(reexpanded_stale),
        "rebuild_from_current_explicit": presence(rebuilt_current),
        "rebuild_with_independent_inverse_support": presence(rebuilt_with_independent_support),
        "original_files_modified": before != [
            hashlib.sha256(path.read_bytes()).hexdigest() for path in inputs
        ],
    }
    if result["original_files_modified"]:
        raise ValueError("A source file changed during the in-memory experiment")
    if result["rebuild_from_current_explicit"] != {
        "WO-04_targets_EQ-17": False,
        "EQ-17_has_WO-04": False,
    }:
        raise ValueError("Another premise now supports this teaching conclusion")
    if result["rebuild_with_independent_inverse_support"] != {
        "WO-04_targets_EQ-17": True,
        "EQ-17_has_WO-04": True,
    }:
        raise ValueError("The independent inverse edge should support both directions")
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare with saved result")
    args = parser.parse_args()
    result = evaluate()
    if args.check:
        saved = json.loads((HERE / "retraction-materialization-results.json").read_text(encoding="utf-8"))
        if result != saved:
            raise SystemExit("Retraction/materialization contrast differs from saved result")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
