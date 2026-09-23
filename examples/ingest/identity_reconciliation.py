"""Show how a reviewed owl:sameAs link, or a false link, changes answers.

All identifiers, name matches and review decisions are authored teaching data.
The program never infers identity from a matching label or serial number.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from owlrl import DeductiveClosure, OWLRL_Semantics
from rdflib import Graph, Literal, Namespace, OWL, RDFS


HERE = Path(__file__).resolve().parent
SAVED = HERE / "identity-results.json"
OB = Namespace("https://example.org/ontology-book/")


def identifiers(graph: Graph, subject: str, predicate: str) -> list[str]:
    return sorted(
        str(value).removeprefix(str(OB))
        for value in graph.objects(OB[subject], OB[predicate])
    )


def graph_for(records: dict, linked_id: str | None = None) -> Graph:
    graph = Graph()
    local = records["local"]
    for row in [local, *records["external_candidates"]]:
        graph.add((OB[row["id"]], RDFS.label, Literal(row["label"], lang="zh")))
    graph.add((OB["WO-04"], OB.targetsAsset, OB[local["id"]]))
    graph.add((OB[local["project_id"]], OB.includesAsset, OB[local["id"]]))
    for row in records["external_candidates"]:
        graph.add((OB[row["project_id"]], OB.includesAsset, OB[row["id"]]))
    if linked_id is not None:
        graph.add((OB[local["id"]], OWL.sameAs, OB[linked_id]))
    DeductiveClosure(OWLRL_Semantics).expand(graph)
    return graph


def report() -> dict:
    records = json.loads((HERE / "identity_records.json").read_text(encoding="utf-8"))
    if records["synthetic"] is not True or records["local"]["id"] != "EQ-17":
        raise ValueError("Unexpected identity teaching fixture")

    local = records["local"]
    candidates = sorted(
        row["id"] for row in records["external_candidates"]
        if row["label"] == local["label"]
    )
    if candidates != ["PUMP-A-17", "PUMP-A-99"]:
        raise ValueError("The same-name candidate fixture changed")

    decisions = {item["external_id"]: item for item in records["authored_review_decisions"]}
    if set(decisions) != set(candidates):
        raise ValueError("Every candidate needs one authored review decision")
    approved = [identifier for identifier, item in decisions.items() if item["decision"] == "approved"]
    rejected = [identifier for identifier, item in decisions.items() if item["decision"] == "rejected"]
    if approved != ["PUMP-A-17"] or rejected != ["PUMP-A-99"]:
        raise ValueError("Expected one approved and one rejected teaching decision")

    base = graph_for(records)
    reviewed = graph_for(records, approved[0])
    false_link = graph_for(records, rejected[0])
    base_targets = identifiers(base, "WO-04", "targetsAsset")
    reviewed_targets = identifiers(reviewed, "WO-04", "targetsAsset")
    false_targets = identifiers(false_link, "WO-04", "targetsAsset")
    false_project_assets = identifiers(false_link, "PRJ-99", "includesAsset")
    if (
        base_targets != ["EQ-17"]
        or reviewed_targets != ["EQ-17", "PUMP-A-17"]
        or false_targets != ["EQ-17", "PUMP-A-99"]
        or false_project_assets != ["EQ-17", "PUMP-A-99"]
        or (OB["EQ-17"], OWL.sameAs, OB["PUMP-A-17"]) in base
        or (OB["EQ-17"], OWL.sameAs, OB["PUMP-A-99"]) in base
    ):
        raise ValueError("The three identity scenarios do not show the expected contrast")

    return {
        "synthetic": True,
        "candidate_rule": "exact_display_name_only",
        "same_name_candidates": candidates,
        "authored_review": {"approved": approved, "rejected": rejected},
        "without_link": {"WO-04_targets_after_owlrl": base_targets},
        "reviewed_link": {
            "asserted_sameAs": ["EQ-17", approved[0]],
            "WO-04_targets_after_owlrl": reviewed_targets,
        },
        "false_link_counterfactual": {
            "asserted_sameAs": ["EQ-17", rejected[0]],
            "WO-04_targets_after_owlrl": false_targets,
            "PRJ-99_assets_after_owlrl": false_project_assets,
        },
        "boundary": "审核决定是作者预置的教学输入，并非自动身份认证。错误的 sameAs 会传播出错误查询结果；本例不声称发现逻辑矛盾或核实了真实设备。",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare with the saved teaching result")
    parser.add_argument("--write", action="store_true", help="update the saved teaching result")
    args = parser.parse_args()
    if args.check and args.write:
        parser.error("--check and --write are mutually exclusive")
    result = report()
    if args.check and result != json.loads(SAVED.read_text(encoding="utf-8")):
        raise SystemExit("Identity reconciliation differs from the saved result")
    output = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.write:
        temporary = SAVED.with_suffix(".json.tmp")
        temporary.write_text(output, encoding="utf-8")
        temporary.replace(SAVED)
    print(output, end="")


if __name__ == "__main__":
    main()
