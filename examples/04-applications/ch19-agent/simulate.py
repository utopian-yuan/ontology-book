"""Simulate a bounded review-task action; never contact an external service."""

from __future__ import annotations

import argparse
import copy
import hashlib
import json
import sys
from datetime import date, datetime
from pathlib import Path

from rdflib import Literal, RDF, XSD


HERE = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[3]
CASE = ROOT / "examples" / "shared" / "case" / "records.json"
OVERLAP_REVISION = ROOT / "examples" / "shared" / "case" / "overlap-revision.json"
INGEST = ROOT / "examples" / "04-applications" / "ch16-ingest"
sys.path.insert(0, str(INGEST))
sys.path.insert(0, str(ROOT / "examples" / "shared" / "case"))
from answer_baseline import effective_procedures  # noqa: E402
from verify_ingest import OB, approved_claims, claim_graph, parse_time, read_fixture, verify_sources  # noqa: E402

NOW = parse_time("2026-03-05T10:00:00Z")
ACTION = "create_review_task"


def digest(proposal: dict) -> str:
    payload = json.dumps(proposal, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def synthetic_evidence_ok(
    proposal: dict, records: dict, *,
    source_fixture: tuple[list[dict], list[dict]] | None = None,
    as_of: datetime = NOW,
) -> bool:
    if records.get("synthetic") is not True:
        return False
    target = proposal["target_asset_id"]
    event = next((item for item in records["events"] if item["id"] == proposal["source_event_id"]), None)
    revision = next(
        (item for item in records["document_revisions"] if item["id"] == proposal["procedure_revision_id"]),
        None,
    )
    if event is None or revision is None:
        return False
    snapshot = date.fromisoformat(records["snapshot_date"])
    if not (
        event["type"] == "component_replacement"
        and event["asset_id"] == target
        and date.fromisoformat(event["occurred_on"]) <= snapshot
        and revision["applies_to_asset_id"] == target
        and revision["status"] == "approved"
        and date.fromisoformat(revision["effective_from"]) <= snapshot
        and (revision["effective_until"] is None or snapshot < date.fromisoformat(revision["effective_until"]))
    ):
        return False

    sources, claims = source_fixture if source_fixture is not None else read_fixture()
    verify_sources(sources, claims)
    active = {item["id"]: item for item in approved_claims(claims, as_of)}
    ids = proposal.get("evidence_claim_ids", [])
    if not ids or len(ids) != len(set(ids)) or any(claim_id not in active for claim_id in ids):
        return False
    evidence = set(claim_graph([active[claim_id] for claim_id in ids]))
    required = {
        (OB[revision["id"]], OB.appliesToAsset, OB[target]),
        (OB[revision["id"]], OB.status, Literal("approved")),
        (OB[revision["id"]], OB.effectiveFrom, Literal(revision["effective_from"], datatype=XSD.date)),
        (OB[revision["id"]], OB.approvedAt, Literal(revision["approved_at"], datatype=XSD.date)),
        (OB[event["id"]], RDF.type, OB.ComponentReplacement),
        (OB[event["id"]], OB.affectsAsset, OB[target]),
        (OB[event["id"]], OB.involvesComponent, OB[event["component_id"]]),
        (OB[event["id"]], OB.occurredOn, Literal(event["occurred_on"], datatype=XSD.date)),
    }
    return required.issubset(evidence)


def apply(
    state: dict, proposal: dict, approval: dict | None, *,
    case_records: dict | None = None,
    source_fixture: tuple[list[dict], list[dict]] | None = None,
    as_of: datetime = NOW,
) -> str:
    """Return a reason code and mutate only the passed in synthetic state."""
    if state.get("synthetic") is not True or proposal.get("action") != ACTION:
        return "unsupported_action"
    if approval is None or approval.get("decision") != "approve":
        return "missing_approval"
    approver = approval.get("approver")
    if "maintenance_reviewer" not in state["roles"].get(approver, []):
        return "role_denied"

    key = proposal["idempotency_key"]
    fingerprint = digest(proposal)
    prior = state["idempotency_records"].get(key)
    if prior:
        if prior["fingerprint"] == fingerprint and prior["approver"] == approver:
            return "idempotent_replay"
        return "idempotency_conflict"

    if proposal["expected_state_version"] != state["version"]:
        return "stale_state"
    if proposal["policy_version"] != state["policy_version"]:
        return "policy_mismatch"
    records = case_records if case_records is not None else json.loads(CASE.read_text(encoding="utf-8"))
    if not synthetic_evidence_ok(proposal, records, source_fixture=source_fixture, as_of=as_of):
        return "insufficient_evidence"
    # The proposal's selected revision is valid on its own, but the current
    # answer must still be unambiguous before this particular action proceeds.
    current_revisions = effective_procedures(
        records, proposal["target_asset_id"], date.fromisoformat(records["snapshot_date"])
    )
    if current_revisions != [proposal["procedure_revision_id"]]:
        return "ambiguous_revision"
    if approval.get("proposal_digest") != fingerprint:
        return "approval_mismatch"
    if approval["approval_id"] in state["consumed_approvals"]:
        return "approval_reused"
    issued, expires = parse_time(approval["issued_at"]), parse_time(approval["expires_at"])
    if not (issued <= as_of < expires):
        return "approval_expired"

    task_id = f"TASK-REV-{len(state['review_tasks']) + 1:03d}"
    state["review_tasks"].append({
        "id": task_id,
        "asset_id": proposal["target_asset_id"],
        "event_id": proposal["source_event_id"],
        "procedure_revision_id": proposal["procedure_revision_id"],
        "status": "pending_human_review",
        "reason": proposal["reason"],
    })
    state["version"] += 1
    state["consumed_approvals"].append(approval["approval_id"])
    state["idempotency_records"][key] = {
        "fingerprint": fingerprint,
        "approver": approver,
        "task_id": task_id,
    }
    return "applied"


def result(
    name: str, state: dict, proposal: dict, approval: dict | None, *,
    case_records: dict | None = None,
    source_fixture: tuple[list[dict], list[dict]] | None = None,
    as_of: datetime = NOW,
) -> dict:
    before_version = state["version"]
    before_count = len(state["review_tasks"])
    outcome = apply(
        state, proposal, approval,
        case_records=case_records, source_fixture=source_fixture, as_of=as_of,
    )
    task_id = None
    if outcome in {"applied", "idempotent_replay"}:
        task_id = state["idempotency_records"][proposal["idempotency_key"]]["task_id"]
        if task_id not in {task["id"] for task in state["review_tasks"]}:
            raise ValueError("The idempotency record does not identify an existing task")
    return {
        "scenario": name,
        "simulated_at": as_of.isoformat(),
        "outcome": outcome,
        "version_before": before_version,
        "version_after": state["version"],
        "tasks_before": before_count,
        "tasks_after": len(state["review_tasks"]),
        "task_id": task_id,
        "proposal_digest": digest(proposal),
        "approval_id": approval["approval_id"] if approval else None,
    }


def scenarios() -> dict:
    initial = json.loads((HERE / "state.json").read_text(encoding="utf-8"))
    proposal = json.loads((HERE / "proposal.json").read_text(encoding="utf-8"))
    approval = json.loads((HERE / "approval.json").read_text(encoding="utf-8"))
    case_records = json.loads(CASE.read_text(encoding="utf-8"))
    output = []

    def independent(name: str, proposal_change: dict | None = None, approval_change: dict | None = None) -> None:
        local_proposal = copy.deepcopy(proposal)
        local_approval = copy.deepcopy(approval)
        if proposal_change:
            local_proposal.update(proposal_change)
        if approval_change:
            local_approval.update(approval_change)
        output.append(result(name, copy.deepcopy(initial), local_proposal, local_approval))

    output.append(result("no_approval", copy.deepcopy(initial), proposal, None))
    independent("wrong_role", approval_change={"approver": "UNKNOWN"})
    independent("stale_version", proposal_change={"expected_state_version": 0})
    independent("missing_evidence", proposal_change={"evidence_claim_ids": ["CL-NOT-FOUND"]})
    independent("changed_parameters", proposal_change={"reason": "参数已经改变"})
    independent("expired_approval", approval_change={"expires_at": "2026-03-05T09:00:00Z"})

    sources, claims = read_fixture()
    pre_action_retraction_at = "2026-03-05T09:45:00Z"
    post_action_retraction_at = "2026-03-05T10:15:00Z"
    retry_at = parse_time("2026-03-05T10:30:00Z")
    if not (
        parse_time(approval["issued_at"]) < parse_time(pre_action_retraction_at) < NOW
        < parse_time(post_action_retraction_at) < retry_at < parse_time(approval["expires_at"])
    ):
        raise ValueError("The teaching retractions must bracket the first action and precede the retry")

    def retracted_fixture(at: str) -> tuple[list[dict], list[dict]]:
        changed = copy.deepcopy(claims)
        applicability = next(item for item in changed if item["id"] == "CL-003")
        applicability["decisions"].append({
            "at": at,
            "state": "retracted",
            "reviewer": "教学审核员丁",
            "reason": "教学反事实：撤回规程适用性声明",
        })
        return sources, changed

    before_fixture = retracted_fixture(pre_action_retraction_at)
    after_fixture = retracted_fixture(post_action_retraction_at)
    if (
        "CL-003" not in {item["id"] for item in approved_claims(before_fixture[1], parse_time(approval["issued_at"]))}
        or "CL-003" in {item["id"] for item in approved_claims(before_fixture[1], NOW)}
        or "CL-003" not in {item["id"] for item in approved_claims(after_fixture[1], NOW)}
        or "CL-003" in {item["id"] for item in approved_claims(after_fixture[1], retry_at)}
    ):
        raise ValueError("The two counterfactuals must change claim state at their stated times")
    output.append(result(
        "source_retracted_before_action", copy.deepcopy(initial), proposal, approval,
        source_fixture=before_fixture,
    ))

    overlap_case = copy.deepcopy(case_records)
    overlap_case["document_revisions"].append(json.loads(OVERLAP_REVISION.read_text(encoding="utf-8")))
    output.append(result(
        "overlapping_current_revisions", copy.deepcopy(initial), proposal, approval,
        case_records=overlap_case,
    ))

    shared = copy.deepcopy(initial)
    output.append(result("approved_action", shared, proposal, approval))
    output.append(result("retry_same_request", shared, proposal, approval))
    output.append(result(
        "retry_after_source_retraction", shared, proposal, approval,
        source_fixture=after_fixture, as_of=retry_at,
    ))
    altered = copy.deepcopy(proposal)
    altered["reason"] = "同一请求键下的另一个动作"
    output.append(result("retry_changed_request", shared, altered, approval, as_of=retry_at))
    return {
        "synthetic": True,
        "simulated_now": NOW.isoformat(),
        "source_retraction_counterfactual": {
            "claim_id": "CL-003",
            "approval_issued_at": approval["issued_at"],
            "retracted_before_action_at": pre_action_retraction_at,
            "retracted_after_action_at": post_action_retraction_at,
            "current_revision_in_unchanged_case_records": effective_procedures(
                case_records,
                proposal["target_asset_id"],
                date.fromisoformat(case_records["snapshot_date"]),
            ),
        },
        "audit": output,
        "final_state": shared,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare against saved simulation report")
    parser.add_argument("--write", action="store_true", help="save the reviewed simulation report")
    args = parser.parse_args()
    if args.check and args.write:
        parser.error("--check and --write are mutually exclusive")
    report = scenarios()
    if args.check:
        saved = json.loads((HERE / "results.json").read_text(encoding="utf-8"))
        if saved != report:
            raise SystemExit("Simulated action results differ from saved report")
    output = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    if args.write:
        temporary = HERE / "results.json.tmp"
        temporary.write_text(output, encoding="utf-8")
        temporary.replace(HERE / "results.json")
    print(output, end="")


if __name__ == "__main__":
    main()
