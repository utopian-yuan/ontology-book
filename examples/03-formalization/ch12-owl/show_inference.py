"""Show two OWL-RL/RDFS entailments and a misleading range entailment."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from owlrl import DeductiveClosure, OWLRL_Semantics
from rdflib import Graph, Literal, Namespace, RDF, RDFS


HERE = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[3]
OB = Namespace("https://example.org/ontology-book/")
ASSET_QUERY = """
PREFIX ob: <https://example.org/ontology-book/>
SELECT ?id WHERE {
  ?asset a ob:Asset ;
         ob:recordId ?id .
}
ORDER BY ?id
"""


def load_graph() -> Graph:
    graph = Graph().parse(ROOT / "examples" / "shared" / "ontology" / "ontology.ttl", format="turtle")
    graph.parse(ROOT / "examples" / "shared" / "ontology" / "data.ttl", format="turtle")
    return graph


def queried_asset_ids(graph: Graph) -> list[str]:
    """Match the same explicit SPARQL pattern on whichever graph is supplied."""
    return [str(row.id) for row in graph.query(ASSET_QUERY)]


def compare_inputs() -> dict:
    subclass = (OB.Equipment, RDFS.subClassOf, OB.Asset)
    equipment_type = (OB["EQ-17"], RDF.type, OB.Equipment)
    explicit_asset = (OB["EQ-17"], RDF.type, OB.Asset)
    five_statements = [
        subclass, equipment_type, (OB["EQ-18"], RDF.type, OB.Equipment),
        (OB["EQ-17"], OB.recordId, Literal("EQ-17")),
        (OB["EQ-18"], OB.recordId, Literal("EQ-18")),
    ]
    source = load_graph()
    if any(triple not in source for triple in five_statements):
        raise ValueError("The five printed input statements must come from the shared graph")
    cases = [
        ("baseline", False, None, None),
        ("remove_tbox", False, subclass, None),
        ("remove_abox", False, equipment_type, None),
        ("full_remove_abox", True, equipment_type, None),
        ("explicit_asset_instead", False, equipment_type, explicit_asset),
    ]
    results = {}
    for name, use_full_graph, remove, add in cases:
        graph = Graph()
        input_statements = source if use_full_graph else five_statements
        for triple in input_statements:
            graph.add(triple)
        if remove is not None:
            graph.remove(remove)
        if add is not None:
            graph.add(add)
        raw = queried_asset_ids(graph)
        DeductiveClosure(OWLRL_Semantics).expand(graph)
        results[name] = {
            "raw": raw,
            "expanded": queried_asset_ids(graph),
            "EQ-17_is_Equipment_after": equipment_type in graph,
        }
    return results


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--compare-inputs", action="store_true",
                        help="run the independent TBox/ABox experiments from section 12.4.2")
    if parser.parse_args().compare_inputs:
        print(json.dumps(compare_inputs(), ensure_ascii=False, indent=2))
        return
    graph = load_graph()
    asset_type = (OB["EQ-17"], RDF.type, OB.Asset)
    inverse_work_order = (OB["EQ-17"], OB.hasWorkOrder, OB["WO-04"])
    before = {
        "EQ-17_is_Asset": asset_type in graph,
        "EQ-17_has_WO-04": inverse_work_order in graph,
    }
    asset_query_before = queried_asset_ids(graph)
    DeductiveClosure(OWLRL_Semantics).expand(graph)
    after = {
        "EQ-17_is_Asset": asset_type in graph,
        "EQ-17_has_WO-04": inverse_work_order in graph,
    }
    asset_query_after = queried_asset_ids(graph)
    if before != {"EQ-17_is_Asset": False, "EQ-17_has_WO-04": False}:
        raise SystemExit("The teaching entailments were already asserted")
    if after != {"EQ-17_is_Asset": True, "EQ-17_has_WO-04": True}:
        raise SystemExit("Expected OWL-RL entailments were not produced")
    if asset_query_before != [] or asset_query_after != ["EQ-17", "EQ-18"]:
        raise SystemExit("The asset query did not reflect materialized class entailments")

    wrong = load_graph()
    wrong.parse(ROOT / "examples" / "shared" / "ontology" / "fixtures" / "wrong-target-type.ttl", format="turtle")
    inferred_type = (OB["CMP-17"], RDF.type, OB.Equipment)
    if inferred_type in wrong:
        raise SystemExit("The misleading type was already asserted")
    DeductiveClosure(OWLRL_Semantics).expand(wrong)
    if inferred_type not in wrong:
        raise SystemExit("Expected range entailment was not produced")

    print(
        json.dumps(
            {
                "before": before,
                "after_owlrl": after,
                "asset_query": {
                    "before_owlrl": asset_query_before,
                    "after_owlrl": asset_query_after,
                },
                "wrong_target_infers_CMP-17_as_Equipment": True,
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
