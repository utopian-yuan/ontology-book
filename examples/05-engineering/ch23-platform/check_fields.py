"""Paper acceptance cases in executable form. All fields are local and synthetic."""

import argparse
import json
from pathlib import Path

DATA = Path(__file__).with_name("mapping.json")
SCOPE = (
    "actor",
    "feedback",
    "revision",
    "defect",
    "evidence",
    "evidenceRevision",
    "project",
    "operation",
    "key",
)


def map_request(data, *, grant=True, approval_project=None, by_name=False):
    case = data["case"]
    if by_name:
        matches = [r for r in data["projects"] if r["name"] == "运维一期"]
    else:
        matches = [r for r in data["projects"] if r["source"] == case["project"]]
    if len(matches) != 1:
        return {"outcome": "ambiguous_project", "candidate_count": len(matches)}
    approval = dict(data["approval"])
    if approval_project:
        approval["project"] = approval_project
    if approval["status"] != "APPROVED" or any(approval[k] != case[k] for k in SCOPE):
        return {"outcome": "approval_mismatch"}
    if not grant:
        return {"outcome": "write_denied"}
    mapping = matches[0]
    return {
        "outcome": "payload_ready",
        "request_key": case["key"],
        "body": {
            "productID": mapping["productID"],
            "project": mapping["project"],
            "title": case["title"],
            "openedBuild": [mapping["builds"][case["version"]]],
        },
    }


def observe(request, target_reply):
    if request["outcome"] != "payload_ready":
        return "not_submitted"
    if target_reply is None:
        return "outcome_unknown"
    if target_reply.get("status") == "success" and type(target_reply.get("id")) is int:
        return f"created:{target_reply['id']}"
    return "requires_inspection"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    options = parser.parse_args()
    data = json.loads(DATA.read_text())
    ready = map_request(data)
    denied = map_request(data, grant=False)
    pending = {**data, "approval": {**data["approval"], "status": "PENDING"}}
    result = {
        "baseline_request": ready,
        "pending_approval": observe(map_request(pending), None),
        "given_success_reply": observe(ready, {"status": "success", "id": 901}),
        "no_reply": observe(ready, None),
        "no_grant": observe(denied, None),
        "wrong_project_approval": map_request(data, approval_project="Q")["outcome"],
        "duplicate_name": map_request(data, by_name=True),
    }
    if options.check:
        expected = {
            "productID": 12,
            "project": 34,
            "title": "V2 导出 XLSX 失败",
            "openedBuild": [55],
        }
        assert (
            data["synthetic"]
            and ready["body"] == expected
            and ready["request_key"] == "K17"
        )
        assert (
            result["given_success_reply"] == "created:901"
            and result["no_reply"] == "outcome_unknown"
        )
        assert (
            result["no_grant"] == "not_submitted"
            and result["wrong_project_approval"] == "approval_mismatch"
        )
        assert result["duplicate_name"] == {
            "outcome": "ambiguous_project",
            "candidate_count": 2,
        }
        assert result["pending_approval"] == "not_submitted"
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
