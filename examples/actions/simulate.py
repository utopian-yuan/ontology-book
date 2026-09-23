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
CASE = HERE.parent / "case" / "records.json"
OVERLAP_REVISION = HERE.parent / "case" / "overlap-revision.json"
INGEST = HERE.parent / "ingest"
sys.path.insert(0, str(INGEST))
sys.path.insert(0, str(HERE.parent / "case"))
from answer_baseline import effective_procedures  # noqa: E402
from verify_ingest import OB, approved_claims, claim_graph, parse_time, read_fixture, verify_sources  # noqa: E402

NOW = parse_time("2026-03-05T10:00:00Z")
ACTION = "create_review_task"


def digest(proposal: dict) -> str:
    payload = json.dumps(proposal, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def synthetic_evidence_ok(proposal: dict, records: dict) -> bool:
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

    sources, claims = read_fixture()
    verify_sources(sources, claims)
    active = {item["id"]: item for item in approved_claims(claims, NOW)}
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


def apply(state: dict, proposal: dict, approval: dict | None, *, case_records: dict | None = None) -> str:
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
    if not synthetic_evidence_ok(proposal, records):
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
    if not (issued <= NOW < expires):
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
    name: str, state: dict, proposal: dict, approval: dict | None, *, case_records: dict | None = None
) -> dict:
    before_version = state["version"]
    before_count = len(state["review_tasks"])
    outcome = apply(state, proposal, approval, case_records=case_records)
    return {
        "scenario": name,
        "outcome": outcome,
        "version_before": before_version,
        "version_after": state["version"],
        "tasks_before": before_count,
        "tasks_after": len(state["review_tasks"]),
        "proposal_digest": digest(proposal),
        "approval_id": approval["approval_id"] if approval else None,
    }


def scenarios() -> dict:
    initial = json.loads((HERE / "state.json").read_text(encoding="utf-8"))
    proposal = json.loads((HERE / "proposal.json").read_text(encoding="utf-8"))
    approval = json.loads((HERE / "approval.json").read_text(encoding="utf-8"))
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

    overlap_case = json.loads(CASE.read_text(encoding="utf-8"))
    overlap_case["document_revisions"].append(json.loads(OVERLAP_REVISION.read_text(encoding="utf-8")))
    output.append(result(
        "overlapping_current_revisions", copy.deepcopy(initial), proposal, approval,
        case_records=overlap_case,
    ))

    shared = copy.deepcopy(initial)
    output.append(result("approved_action", shared, proposal, approval))
    output.append(result("retry_same_request", shared, proposal, approval))
    altered = copy.deepcopy(proposal)
    altered["reason"] = "同一请求键下的另一个动作"
    output.append(result("retry_changed_request", shared, altered, approval))
    return {"synthetic": True, "simulated_now": NOW.isoformat(), "audit": output, "final_state": shared}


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
