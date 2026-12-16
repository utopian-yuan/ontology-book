"""Ask CQ-02 and attempt a first write on the same synthetic review snapshot."""
import argparse
import copy
import json
import sys

from simulate import HERE, approved_claims, parse_time, read_fixture, result

for directory in ("shared/maintenance-review", "03-formalization/ch13-sparql"):
    sys.path.insert(0, str(HERE.parents[1] / directory))

from run_pipeline import reviewed_view  # noqa: E402
from run_queries import run as query  # noqa: E402


def compare() -> list[dict]:
    sources, baseline = read_fixture()
    initial, proposal, approval = [
        json.loads((HERE / f"{name}.json").read_text(encoding="utf-8"))
        for name in ("state", "proposal", "approval")
    ]
    rows = []
    for withdrawn, time in ((None, "10:30"), ("CL-007", "10:30"),
                            ("CL-003", "10:30"), (None, "11:00")):
        claims = copy.deepcopy(baseline)
        if withdrawn:
            next(c for c in claims if c["id"] == withdrawn)["decisions"].append({
                "at": "2026-03-05T10:15:00Z", "state": "retracted",
                "reviewer": "教学审核员丁", "reason": "只撤回这一项，比较查询与首次建单",
            })
        at = parse_time(f"2026-03-05T{time}:00Z")
        selected = approved_claims(claims, at)
        answer = query(reviewed_view(claims, selected))["CQ-02_effective_procedures"]
        write = result("first_attempt", copy.deepcopy(initial), proposal, approval,
                       as_of=at, source_fixture=(sources, claims))
        rows.append({"withdrawn": withdrawn, "at": time, "versions": answer,
                     "first_write": write["outcome"], "new_tasks": write["tasks_after"] - write["tasks_before"]})
    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    trials = compare()
    r2 = ["PROC-07@r2"]
    expected = [(None, "10:30", r2, "applied", 1),
                ("CL-007", "10:30", r2, "insufficient_evidence", 0),
                ("CL-003", "10:30", [], "insufficient_evidence", 0),
                (None, "11:00", r2, "approval_expired", 0)]
    if args.check and [tuple(row.values()) for row in trials] != expected:
        raise SystemExit(f"Unexpected query or write: {trials}")
    print(json.dumps(trials, indent=2, ensure_ascii=False))
