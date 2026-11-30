"""Compare lost acknowledgements and retries in a purely in-memory task service."""

from __future__ import annotations

import argparse
import copy
import hashlib
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[3]


class NoResponse(Exception):
    """The caller cannot tell whether the request committed."""


class TaskService:
    def __init__(self, *, deduplicate: bool) -> None:
        self.deduplicate = deduplicate
        self.tasks: list[dict] = []
        self.requests: dict[str, tuple[str, str]] = {}

    def create(self, request_key: str, payload_digest: str, *, failure: str = "none") -> dict:
        if failure not in {"none", "before_commit", "after_commit"}:
            raise ValueError(f"Unknown failure point: {failure}")
        if failure == "before_commit":
            raise NoResponse
        if self.deduplicate and request_key in self.requests:
            old_digest, task_id = self.requests[request_key]
            if old_digest != payload_digest:
                return {"outcome": "parameter_conflict", "task_id": None}
            return {"outcome": "replayed_result", "task_id": task_id}
        task_id = f"TASK-EXT-{len(self.tasks) + 1:03d}"
        self.tasks.append({"id": task_id, "request_key": request_key})
        if self.deduplicate:
            self.requests[request_key] = (payload_digest, task_id)
        if failure == "after_commit":
            raise NoResponse
        return {"outcome": "created", "task_id": task_id}


def call(service: TaskService, key: str, fingerprint: str, *, failure: str = "none") -> dict:
    try:
        return service.create(key, fingerprint, failure=failure)
    except NoResponse:
        return {"outcome": "no_response", "task_id": None}


def report() -> dict:
    proposal = json.loads((HERE / "proposal.json").read_text(encoding="utf-8"))
    key = proposal["idempotency_key"]
    canonical = json.dumps(proposal, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    fingerprint = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    approval = json.loads((HERE / "approval.json").read_text(encoding="utf-8"))
    if approval["proposal_digest"] != fingerprint:
        raise ValueError("The lost-response example must use the approved teaching proposal")

    before = TaskService(deduplicate=False)
    before_call = call(before, key, fingerprint, failure="before_commit")
    after = TaskService(deduplicate=False)
    after_call = call(after, key, fingerprint, failure="after_commit")
    after_first_count = len(after.tasks)
    if before_call != after_call or before_call["outcome"] != "no_response":
        raise ValueError("The caller must see the same missing response in both cases")

    blind_retry = call(after, key, fingerprint)
    paused = TaskService(deduplicate=False)
    paused_first = call(paused, key, fingerprint, failure="after_commit")
    contracted = TaskService(deduplicate=True)
    contracted_first = call(contracted, key, fingerprint, failure="after_commit")
    contracted_retry = call(contracted, key, fingerprint)
    changed = copy.deepcopy(proposal)
    changed["reason"] = "同一请求键下的不同内容"
    changed_canonical = json.dumps(changed, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    changed_fingerprint = hashlib.sha256(changed_canonical.encode("utf-8")).hexdigest()
    changed_retry = call(contracted, key, changed_fingerprint)

    result = {
        "synthetic": True,
        "external_service_contacted": False,
        "main_action_preconditions_rechecked": False,
        "request_key": key,
        "proposal_digest": fingerprint,
        "indistinguishable_to_caller": [
            {
                "failure_point": "before_commit",
                "caller_result": before_call,
                "test_harness_task_count": len(before.tasks),
            },
            {
                "failure_point": "after_commit",
                "caller_result": after_call,
                "test_harness_task_count": after_first_count,
            },
        ],
        "blind_retry_without_service_contract": {
            "retry_result": blind_retry,
            "test_harness_task_ids": [task["id"] for task in after.tasks],
        },
        "pause_without_service_contract": {
            "caller_result": paused_first,
            "retry_sent": False,
            "caller_knows_commit_state": False,
            "test_harness_task_ids": [task["id"] for task in paused.tasks],
        },
        "service_contract_with_stable_key": {
            "first_caller_result": contracted_first,
            "retry_result": contracted_retry,
            "changed_payload_result": changed_retry,
            "test_harness_task_ids": [task["id"] for task in contracted.tasks],
        },
    }
    if (
        result["indistinguishable_to_caller"][0]["test_harness_task_count"] != 0
        or result["indistinguishable_to_caller"][1]["test_harness_task_count"] != 1
        or result["blind_retry_without_service_contract"]["test_harness_task_ids"]
        != ["TASK-EXT-001", "TASK-EXT-002"]
        or result["pause_without_service_contract"]["caller_result"] != before_call
        or result["service_contract_with_stable_key"]["retry_result"]
        != {"outcome": "replayed_result", "task_id": "TASK-EXT-001"}
        or result["service_contract_with_stable_key"]["changed_payload_result"]
        != {"outcome": "parameter_conflict", "task_id": None}
        or result["service_contract_with_stable_key"]["test_harness_task_ids"] != ["TASK-EXT-001"]
    ):
        raise ValueError("The lost-acknowledgement teaching cases differ")
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare with the saved teaching report")
    parser.add_argument("--write", action="store_true", help="save the reviewed teaching report")
    args = parser.parse_args()
    if args.check and args.write:
        parser.error("--check and --write are mutually exclusive")
    output = report()
    if args.check:
        saved = json.loads((HERE / "unknown-outcome-results.json").read_text(encoding="utf-8"))
        if saved != output:
            raise SystemExit("Lost-acknowledgement results differ from saved report")
    if args.write:
        temporary = HERE / "unknown-outcome-results.json.tmp"
        temporary.write_text(json.dumps(output, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        temporary.replace(HERE / "unknown-outcome-results.json")
    print(json.dumps(output, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
