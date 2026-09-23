"""Carry reviewed synthetic claims through query, evidence and an in-memory action.

This exercise replaces source-managed keys in the authored RDF fixture with
reviewed claims. All other fixture facts remain author-written.
"""

from __future__ import annotations

import argparse
import copy
import json
import sys
from pathlib import Path

from pyshacl import validate
from rdflib import Graph, Namespace, RDF


HERE = Path(__file__).resolve().parent
EXAMPLES = HERE.parent
for directory in ("actions", "ingest", "ontology", "retrieval"):
    sys.path.insert(0, str(EXAMPLES / directory))

from evaluate import structured_rank  # noqa: E402
from run_queries import run as run_queries  # noqa: E402
from simulate import NOW, apply, digest  # noqa: E402
from verify_ingest import approved_claims, claim_graph, read_fixture, verify_sources  # noqa: E402


OB = Namespace("https://example.org/ontology-book/")
RESULT = HERE / "pipeline-results.json"


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def reviewed_view(claims: list[dict], accepted: list[dict]) -> Graph:
    graph = Graph().parse(EXAMPLES / "ontology" / "data.ttl", format="turtle")
    # The authored baseline cannot silently keep an old or rejected value for
    # a source-managed subject/predicate pair.
    for subject, predicate in {(c["subject"], c["predicate"]) for c in claims}:
        graph.remove((OB[subject], RDF.type if predicate == "rdf:type" else OB[predicate], None))
    for triple in claim_graph(accepted):
        graph.add(triple)
    return graph


def run() -> dict:
    case = read_json(EXAMPLES / "case" / "records.json")
    corpus = read_json(EXAMPLES / "retrieval" / "corpus.json")
    if case.get("synthetic") is not True or corpus.get("synthetic") is not True:
        raise ValueError("The pipeline accepts only the synthetic teaching fixtures")
    question_set = read_json(EXAMPLES / "retrieval" / "questions.json")
    if case["snapshot_date"] != question_set["fixed_snapshot"] or case["snapshot_date"] != NOW.date().isoformat():
        raise ValueError("Case, retrieval and review dates must refer to the same teaching day")

    sources, claims = read_fixture()
    verify_sources(sources, claims)
    accepted = approved_claims(claims, NOW)
    published = Graph().parse(EXAMPLES / "ingest" / "accepted-facts.ttl", format="turtle")
    if set(published) != set(claim_graph(accepted)):
        raise ValueError("Published facts differ from currently reviewed source claims")
    graph = reviewed_view(claims, accepted)

    shapes = Graph().parse(EXAMPLES / "ontology" / "shapes.ttl", format="turtle")
    conforms, _, _ = validate(data_graph=graph, shacl_graph=shapes, inference="none")
    if not conforms:
        raise ValueError("The reviewed teaching view does not satisfy its SHACL shapes")

    answers = run_queries(graph)
    expected = read_json(EXAMPLES / "case" / "expected-answers.json")
    if answers != expected:
        raise ValueError("Queries over the reviewed view differ from the case answers")
    revision_ids = answers["CQ-02_effective_procedures"]
    if len(revision_ids) != 1:
        raise ValueError("A review task needs exactly one applicable revision in this exercise")
    revision_id = revision_ids[0]
    target_id = "EQ-17"  # The fixed CQ-02 query asks about this synthetic asset.
    supporting = [
        claim for claim in accepted
        if (claim["subject"], claim["predicate"], claim["object"])
        == (revision_id, "appliesToAsset", target_id)
    ]
    if len(supporting) != 1:
        raise ValueError("The applicable revision needs one reviewed applicability claim")
    claim = supporting[0]

    question = next(
        item["question"] for item in question_set["questions"]
        if item["key"] == "CQ-02_effective_procedures"
    )
    candidates = structured_rank(revision_ids, question, corpus["chunks"])
    if not candidates:
        raise ValueError("No current synthetic text chunk matches the query result")
    chunk_id = candidates[0]
    events = [
        event for event in case["events"]
        if event["type"] == "component_replacement" and event["asset_id"] == target_id
    ]
    if len(events) != 1:
        raise ValueError("The fixed exercise needs exactly one relevant event")
    event = events[0]
    revisions = [item for item in case["document_revisions"] if item["id"] == revision_id]
    if len(revisions) != 1:
        raise ValueError("The query result needs one matching revision record")
    revision = revisions[0]
    required_facts = [
        (revision_id, "appliesToAsset", target_id),
        (revision_id, "status", "approved"),
        (revision_id, "effectiveFrom", revision["effective_from"]),
        (revision_id, "approvedAt", revision["approved_at"]),
        (event["id"], "rdf:type", "ComponentReplacement"),
        (event["id"], "affectsAsset", target_id),
        (event["id"], "involvesComponent", event["component_id"]),
        (event["id"], "occurredOn", event["occurred_on"]),
    ]
    evidence_ids = []
    for fact in required_facts:
        matches = [item["id"] for item in accepted if (
            item["subject"], item["predicate"], item["object"]
        ) == fact]
        if len(matches) != 1:
            raise ValueError(f"Expected one reviewed claim for {fact}")
        evidence_ids.append(matches[0])

    proposal = read_json(EXAMPLES / "actions" / "proposal.json")
    proposal.update({
        "target_asset_id": target_id,
        "source_event_id": event["id"],
        "procedure_revision_id": revision_id,
        "evidence_claim_ids": evidence_ids,
    })
    approval = read_json(EXAMPLES / "actions" / "approval.json")
    state = copy.deepcopy(read_json(EXAMPLES / "actions" / "state.json"))
    outcome = apply(state, proposal, approval)
    if outcome != "applied" or len(state["review_tasks"]) != 1:
        raise ValueError(f"The in-memory task was not created: {outcome}")

    # This is an in-memory source-exclusion counterexample, not a new review
    # decision written to the claims ledger or a complete revocation workflow.
    without_claim = reviewed_view(claims, [item for item in accepted if item["id"] != claim["id"]])
    without_applicability_answer = run_queries(without_claim)["CQ-02_effective_procedures"]
    if without_applicability_answer:
        raise ValueError("The answer survived removal of its reviewed applicability claim")
    without_order_claim = reviewed_view(claims, [item for item in accepted if item["id"] != "CL-002"])
    without_order_answer = run_queries(without_order_claim)["CQ-03_open_work_orders"]
    if without_order_answer:
        raise ValueError("The open work order survived removal of its reviewed target claim")
    without_status = reviewed_view(claims, [item for item in accepted if item["id"] != "CL-005"])
    without_status_answer = run_queries(without_status)["CQ-02_effective_procedures"]
    if without_status_answer:
        raise ValueError("The applicable revision survived removal of its reviewed status claim")
    without_event_type = reviewed_view(claims, [item for item in accepted if item["id"] != "CL-008"])
    without_event_answer = run_queries(without_event_type)["CQ-05_component_events"]
    if without_event_answer:
        raise ValueError("The replacement survived removal of its reviewed event type")
    missing_event_evidence = copy.deepcopy(proposal)
    missing_event_evidence["evidence_claim_ids"].remove("CL-008")
    rejected_state = copy.deepcopy(read_json(EXAMPLES / "actions" / "state.json"))
    rejected_action = apply(rejected_state, missing_event_evidence, approval)
    if rejected_action != "insufficient_evidence" or rejected_state["review_tasks"]:
        raise ValueError("The action survived omission of its reviewed event type evidence")

    source = next(item for item in sources if item["id"] == claim["source_version"])
    return {
        "synthetic": True,
        "review_time": NOW.isoformat(),
        "reviewed_claim_ids": sorted(item["id"] for item in accepted),
        "source_managed_keys": sorted({f"{c['subject']} / {c['predicate']}" for c in claims}),
        "reviewed_view_shacl_conforms": bool(conforms),
        "cq02_answer": revision_ids,
        "cq02_applicability_source": {
            "claim_id": claim["id"],
            "source_version": source["id"],
            "source_file": source["file"],
            "locator": claim["locator"],
        },
        "selected_teaching_chunk": chunk_id,
        "proposal_evidence_claim_ids": evidence_ids,
        "proposal_digest": digest(proposal),
        "simulated_action": {
            "outcome": outcome,
            "task": state["review_tasks"][0],
        },
        "without_applicability_claim": {
            "cq02_answer": without_applicability_answer,
            "action": "blocked_before_proposal",
        },
        "without_work_order_target_claim": {
            "cq03_answer": without_order_answer,
        },
        "without_revision_status_claim": {
            "cq02_answer": without_status_answer,
        },
        "without_event_type_claim": {
            "cq05_answer": without_event_answer,
        },
        "without_event_evidence_in_proposal": {
            "action": rejected_action,
            "tasks_after": len(rejected_state["review_tasks"]),
        },
        "unreviewed_inputs": [
            "九条来源声明只来自作者编写的合成资料和虚构审核，不能证明真实来源权威性",
            "除九条来源审核管理的 RDF 事实外，其余实例仍由作者编写；r2 未设截止日也是作者假设",
            "检索片段由作者编写，模拟操作者身份与审批凭据也只是预置样本",
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare with the saved pipeline result")
    parser.add_argument("--write", action="store_true", help="save the reviewed pipeline result")
    args = parser.parse_args()
    if args.check and args.write:
        parser.error("--check and --write are mutually exclusive")
    result = run()
    if args.check and read_json(RESULT) != result:
        raise SystemExit("Pipeline result differs from the saved report")
    output = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.write:
        temporary = RESULT.with_suffix(".json.tmp")
        temporary.write_text(output, encoding="utf-8")
        temporary.replace(RESULT)
    print(output, end="")


if __name__ == "__main__":
    main()
