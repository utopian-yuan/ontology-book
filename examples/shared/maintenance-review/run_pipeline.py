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
from rdflib import Graph, Literal, Namespace, RDF, XSD


HERE = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[3]
EXAMPLES = ROOT / "examples"
for directory in (
    "04-applications/ch19-agent",
    "04-applications/ch16-ingest",
    "03-formalization/ch13-sparql",
    "04-applications/ch18-rag",
):
    sys.path.insert(0, str(EXAMPLES / directory))

from evaluate import lexical_rank, structured_rank  # noqa: E402
from run_queries import run as run_queries  # noqa: E402
from simulate import NOW, apply, digest  # noqa: E402
from verify_ingest import approved_claims, claim_graph, parse_time, read_fixture, verify_sources  # noqa: E402


OB = Namespace("https://example.org/ontology-book/")
SH = Namespace("http://www.w3.org/ns/shacl#")
RESULT = HERE / "pipeline-results.json"
PROPOSAL_AT = parse_time("2026-03-05T09:25:00Z")
RETRACTION_AT = "2026-03-05T09:45:00Z"


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def reviewed_view(claims: list[dict], accepted: list[dict]) -> Graph:
    graph = Graph().parse(ROOT / "examples" / "shared" / "ontology" / "data.ttl", format="turtle")
    # The authored baseline cannot silently keep an old or rejected value for
    # a source-managed subject/predicate pair.
    for subject, predicate in {(c["subject"], c["predicate"]) for c in claims}:
        graph.remove((OB[subject], RDF.type if predicate == "rdf:type" else OB[predicate], None))
    for triple in claim_graph(accepted):
        graph.add(triple)
    return graph


def run() -> dict:
    case = read_json(ROOT / "examples" / "shared" / "case" / "records.json")
    corpus = read_json(ROOT / "examples" / "04-applications" / "ch18-rag" / "corpus.json")
    if case.get("synthetic") is not True or corpus.get("synthetic") is not True:
        raise ValueError("The pipeline accepts only the synthetic teaching fixtures")
    question_set = read_json(ROOT / "examples" / "04-applications" / "ch18-rag" / "questions.json")
    if case["snapshot_date"] != question_set["fixed_snapshot"] or case["snapshot_date"] != NOW.date().isoformat():
        raise ValueError("Case, retrieval and review dates must refer to the same teaching day")

    sources, claims = read_fixture()
    verify_sources(sources, claims)
    accepted = approved_claims(claims, PROPOSAL_AT)
    current_accepted = approved_claims(claims, NOW)
    if {item["id"] for item in accepted} != {item["id"] for item in current_accepted}:
        raise ValueError("The baseline claims changed between proposal and action")
    original_ledger_digest = digest({"claims": claims})
    published = Graph().parse(ROOT / "examples" / "04-applications" / "ch16-ingest" / "accepted-facts.ttl", format="turtle")
    if set(published) != set(claim_graph(current_accepted)):
        raise ValueError("Published facts differ from currently reviewed source claims")
    graph = reviewed_view(claims, accepted)

    shapes = Graph().parse(ROOT / "examples" / "shared" / "ontology" / "shapes.ttl", format="turtle")
    conforms, _, _ = validate(data_graph=graph, shacl_graph=shapes, inference="none")
    if not conforms:
        raise ValueError("The reviewed teaching view does not satisfy its SHACL shapes")

    answers = run_queries(graph)
    expected = read_json(ROOT / "examples" / "shared" / "case" / "expected-answers.json")
    if answers != expected:
        raise ValueError("Queries over the reviewed view differ from the case answers")
    revision_ids = answers["CQ-02_effective_procedures"]
    baseline_at_action_answer = run_queries(reviewed_view(claims, current_accepted))[
        "CQ-02_effective_procedures"
    ]
    if baseline_at_action_answer != revision_ids:
        raise ValueError("The unchanged ledger produced a different answer at action time")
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

    proposal = read_json(ROOT / "examples" / "04-applications" / "ch19-agent" / "proposal.json")
    proposal.update({
        "target_asset_id": target_id,
        "source_event_id": event["id"],
        "procedure_revision_id": revision_id,
        "evidence_claim_ids": evidence_ids,
    })
    approval = read_json(ROOT / "examples" / "04-applications" / "ch19-agent" / "approval.json")
    if not (PROPOSAL_AT < parse_time(approval["issued_at"]) < parse_time(RETRACTION_AT) < NOW):
        raise ValueError("The proposal, approval, retraction and action times are out of order")
    state = copy.deepcopy(read_json(ROOT / "examples" / "04-applications" / "ch19-agent" / "state.json"))
    outcome = apply(state, proposal, approval)
    if outcome != "applied" or len(state["review_tasks"]) != 1:
        raise ValueError(f"The in-memory task was not created: {outcome}")

    # This is an in-memory source-exclusion counterexample, not a new review
    # decision written to the claims ledger or a complete revocation workflow.
    without_claim = reviewed_view(claims, [item for item in accepted if item["id"] != claim["id"]])
    without_applicability_answer = run_queries(without_claim)["CQ-02_effective_procedures"]
    without_applicability_conforms, _, _ = validate(
        data_graph=without_claim, shacl_graph=shapes, inference="none"
    )
    if without_applicability_answer or not without_applicability_conforms:
        raise ValueError("The applicability-removal query/SHACL contrast differs")
    without_order_claim = reviewed_view(claims, [item for item in accepted if item["id"] != "CL-002"])
    without_order_answer = run_queries(without_order_claim)["CQ-03_open_work_orders"]
    if without_order_answer:
        raise ValueError("The open work order survived removal of its reviewed target claim")
    without_status = reviewed_view(claims, [item for item in accepted if item["id"] != "CL-005"])
    without_status_answer = run_queries(without_status)["CQ-02_effective_procedures"]
    if without_status_answer:
        raise ValueError("The applicable revision survived removal of its reviewed status claim")
    without_start = reviewed_view(claims, [item for item in accepted if item["id"] != "CL-006"])
    without_start_answer = run_queries(without_start)["CQ-02_effective_procedures"]
    without_start_conforms, without_start_report, _ = validate(
        data_graph=without_start, shacl_graph=shapes, inference="none"
    )
    start_violations = sorted({
        (
            str(without_start_report.value(item, SH.focusNode)).removeprefix(str(OB)),
            str(without_start_report.value(item, SH.resultPath)).removeprefix(str(OB)),
            str(without_start_report.value(item, SH.sourceConstraintComponent)).removeprefix(str(SH)),
        )
        for item in without_start_report.objects(None, SH.result)
    })
    if (
        without_start_answer
        or without_start_conforms
        or start_violations != [("PROC-07@r2", "effectiveFrom", "MinCountConstraintComponent")]
    ):
        raise ValueError("The effective-start-removal query/SHACL contrast differs")
    without_event_type = reviewed_view(claims, [item for item in accepted if item["id"] != "CL-008"])
    without_event_answer = run_queries(without_event_type)["CQ-05_component_events"]
    if without_event_answer:
        raise ValueError("The replacement survived removal of its reviewed event type")
    missing_event_evidence = copy.deepcopy(proposal)
    missing_event_evidence["evidence_claim_ids"].remove("CL-008")
    rejected_state = copy.deepcopy(read_json(ROOT / "examples" / "04-applications" / "ch19-agent" / "state.json"))
    rejected_action = apply(rejected_state, missing_event_evidence, approval)
    if rejected_action != "insufficient_evidence" or rejected_state["review_tasks"]:
        raise ValueError("The action survived omission of its reviewed event type evidence")

    # Replay a single synthetic timeline. The proposal and approval stay fixed;
    # only the CL-003 review decision changes before the 10:00 action attempt.
    retracted_claims = copy.deepcopy(claims)
    applicability = next(item for item in retracted_claims if item["id"] == claim["id"])
    applicability["decisions"].append({
        "at": RETRACTION_AT,
        "state": "retracted",
        "reviewer": "教学审核员丁",
        "reason": "反事实：执行前复核发现适用设备依据不足",
    })
    after_retraction = approved_claims(retracted_claims, NOW)
    retracted_ledger_digest = digest({"claims": retracted_claims})
    after_answer = run_queries(reviewed_view(retracted_claims, after_retraction))[
        "CQ-02_effective_procedures"
    ]
    unchanged_text_top1 = lexical_rank(
        question, corpus["chunks"], exact_token_weight=2
    )[:1]
    current_structured_top1 = structured_rank(
        after_answer, question, corpus["chunks"]
    )[:1]
    blocked_state = copy.deepcopy(read_json(ROOT / "examples" / "04-applications" / "ch19-agent" / "state.json"))
    blocked_action = apply(
        blocked_state, proposal, approval,
        source_fixture=(sources, retracted_claims), as_of=NOW,
    )
    if (
        claim["id"] in {item["id"] for item in after_retraction}
        or original_ledger_digest == retracted_ledger_digest
        or after_answer
        or unchanged_text_top1 != [chunk_id]
        or current_structured_top1
        or digest(proposal) != approval["proposal_digest"]
        or blocked_action != "insufficient_evidence"
        or blocked_state["review_tasks"]
    ):
        raise ValueError("The post-approval retraction counterfactual differs")

    # A separate timeline withdraws only the source claim for the document's
    # approvedAt value. CQ-02 and K03 do not use that value, but this teaching
    # action contract explicitly requires its reviewed claim before execution.
    date_claim_id = "CL-007"
    date_retracted_claims = copy.deepcopy(claims)
    date_claim = next(item for item in date_retracted_claims if item["id"] == date_claim_id)
    date_claim["decisions"].append({
        "at": RETRACTION_AT,
        "state": "retracted",
        "reviewer": "教学审核员丁",
        "reason": "反事实：文档所载批准日期的来源待核",
    })
    date_ledger_digest = digest({"claims": date_retracted_claims})
    date_current = approved_claims(date_retracted_claims, NOW)
    date_graph = reviewed_view(date_retracted_claims, date_current)
    date_approval_values = sorted(
        str(value) for value in date_graph.objects(OB[revision_id], OB.approvedAt)
    )
    date_answer = run_queries(date_graph)["CQ-02_effective_procedures"]
    date_conforms, _, _ = validate(
        data_graph=date_graph, shacl_graph=shapes, inference="none"
    )
    date_structured_top1 = structured_rank(date_answer, question, corpus["chunks"])[:1]
    date_blocked_state = copy.deepcopy(read_json(ROOT / "examples" / "04-applications" / "ch19-agent" / "state.json"))
    date_blocked_action = apply(
        date_blocked_state, proposal, approval,
        source_fixture=(sources, date_retracted_claims), as_of=NOW,
    )
    if (
        date_claim_id in {item["id"] for item in date_current}
        or date_ledger_digest in {original_ledger_digest, retracted_ledger_digest}
        or date_approval_values
        or date_answer != revision_ids
        or not date_conforms
        or date_structured_top1 != [chunk_id]
        or digest(proposal) != approval["proposal_digest"]
        or date_blocked_action != "insufficient_evidence"
        or date_blocked_state["review_tasks"]
    ):
        raise ValueError("The document-date retraction boundary differs")

    # The three reviewed positive CQ-02 conditions are not a complete proof
    # of the answer. Its OPTIONAL end-date check also depends on the authored
    # graph having no effectiveUntil value for r2. Add one only in this copy.
    reviewed_cq02_claim_ids = evidence_ids[:3]
    if reviewed_cq02_claim_ids != ["CL-003", "CL-005", "CL-006"]:
        raise ValueError("The CQ-02 reviewed positive conditions changed")
    authored_end_graph = reviewed_view(claims, current_accepted)
    if list(authored_end_graph.objects(OB[revision_id], OB.effectiveUntil)):
        raise ValueError("The baseline r2 unexpectedly has a closing date")
    end_date_statement = (
        OB[revision_id], OB.effectiveUntil, Literal("2026-03-05", datatype=XSD.date)
    )
    authored_end_graph.add(end_date_statement)
    end_date_answer = run_queries(authored_end_graph)["CQ-02_effective_procedures"]
    end_date_conforms, _, _ = validate(
        data_graph=authored_end_graph, shacl_graph=shapes, inference="none"
    )
    if end_date_answer or not end_date_conforms:
        raise ValueError("The authored closing-date counterfactual differs")

    source = next(item for item in sources if item["id"] == claim["source_version"])
    return {
        "synthetic": True,
        "proposal_replayed_at": PROPOSAL_AT.isoformat(),
        "approval_issued_at": approval["issued_at"],
        "review_time": NOW.isoformat(),
        "review_ledger_content_sha256": original_ledger_digest,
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
            "shacl_conforms": bool(without_applicability_conforms),
            "action": "blocked_before_proposal",
        },
        "without_work_order_target_claim": {
            "cq03_answer": without_order_answer,
        },
        "without_revision_status_claim": {
            "cq02_answer": without_status_answer,
        },
        "without_effective_start_claim": {
            "cq02_answer": without_start_answer,
            "shacl_conforms": bool(without_start_conforms),
            "shacl_violations": [
                {"focus_node": focus, "path": path, "constraint": constraint}
                for focus, path, constraint in start_violations
            ],
        },
        "without_event_type_claim": {
            "cq05_answer": without_event_answer,
        },
        "without_event_evidence_in_proposal": {
            "action": rejected_action,
            "tasks_after": len(rejected_state["review_tasks"]),
        },
        "after_approval_before_action_retraction": {
            "claim_id": claim["id"],
            "retracted_at": RETRACTION_AT,
            "action_checked_at": NOW.isoformat(),
            "review_ledger_content_sha256": retracted_ledger_digest,
            "same_time_original_ledger_cq02_answer": baseline_at_action_answer,
            "current_graph_cq02_answer": after_answer,
            "unchanged_text_exact_weighted_top1": unchanged_text_top1,
            "current_graph_guided_top1": current_structured_top1,
            "proposal_digest_unchanged": True,
            "action": blocked_action,
            "tasks_after": len(blocked_state["review_tasks"]),
            "scope": "Only the in-memory CL-003 review decision changes; the authored chunks, preloaded approval and proposal stay unchanged. No real index, cache or external task system is updated.",
        },
        "document_date_claim_retraction": {
            "claim_id": date_claim_id,
            "retracted_at": RETRACTION_AT,
            "action_checked_at": NOW.isoformat(),
            "review_ledger_content_sha256": date_ledger_digest,
            "current_graph_approved_at_values": date_approval_values,
            "current_graph_cq02_answer": date_answer,
            "shacl_conforms": bool(date_conforms),
            "current_graph_guided_top1": date_structured_top1,
            "proposal_digest_unchanged": True,
            "action": date_blocked_action,
            "tasks_after": len(date_blocked_state["review_tasks"]),
            "scope": "A separate in-memory timeline retracts only CL-007. The authored K03 text, preloaded approval and proposal stay unchanged; no external action or index is run.",
        },
        "authored_end_date_counterfactual": {
            "added_statement": "PROC-07@r2 effectiveUntil 2026-03-05",
            "review_ledger_content_sha256": original_ledger_digest,
            "reviewed_positive_condition_claim_ids": reviewed_cq02_claim_ids,
            "baseline_cq02_answer": baseline_at_action_answer,
            "changed_cq02_answer": end_date_answer,
            "shacl_conforms": bool(end_date_conforms),
            "scope": "Only a separate in-memory copy of the authored RDF view gains an exclusive closing date. The review ledger and its three positive CQ-02 claims are unchanged; no source decision, real document or action is modified.",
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
