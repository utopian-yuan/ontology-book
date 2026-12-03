"""Compare a retracted reviewed fact with an unchanged teaching text index.

This is an in-memory counterfactual, not an indexer, ACL, or live source test.
"""

from __future__ import annotations

import argparse
import copy
import hashlib
import json
import sys
from pathlib import Path

from evaluate import lexical_rank, structured_rank


HERE = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[3]
EXAMPLES = ROOT / "examples"
for directory in (
    "shared/maintenance-review",
    "04-applications/ch16-ingest",
    "03-formalization/ch13-sparql",
):
    sys.path.insert(0, str(EXAMPLES / directory))

from run_pipeline import reviewed_view  # noqa: E402
from run_queries import run as run_queries  # noqa: E402
from verify_ingest import approved_claims, parse_time, read_fixture, verify_sources  # noqa: E402


RESULT = HERE / "index-freshness-results.json"
QUESTION_KEY = "CQ-02_effective_procedures"
BASELINE_AT = "2026-03-05T10:00:00Z"
RETRACTED_AT = "2026-03-05T10:15:00Z"
RECHECK_AT = "2026-03-05T10:30:00Z"
REQUIRED_CLAIMS = {
    "CL-003": ("PROC-07@r2", "appliesToAsset", "EQ-17"),
    "CL-005": ("PROC-07@r2", "status", "approved"),
    "CL-006": ("PROC-07@r2", "effectiveFrom", "2026-03-01"),
}
APPROVAL_DATE_CLAIM = ("CL-007", ("PROC-07@r2", "approvedAt", "2026-02-27"))


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def run() -> dict:
    sources, claims = read_fixture()
    verify_sources(sources, claims)
    corpus = read_json(HERE / "corpus.json")
    questions = read_json(HERE / "questions.json")
    if corpus.get("synthetic") is not True or questions["fixed_snapshot"] != "2026-03-05":
        raise ValueError("The freshness exercise requires the fixed synthetic snapshot")
    question = next(item for item in questions["questions"] if item["key"] == QUESTION_KEY)
    chunks = corpus["chunks"]
    k03 = next(item for item in chunks if item["id"] == "K03")
    if question["gold_evidence_ids"] != ["K03"] or not k03["current"]:
        raise ValueError("The teaching question or K03 marker changed")
    k03_text_sha256 = hashlib.sha256(k03["text"].encode("utf-8")).hexdigest()

    claims_by_id = {claim["id"]: claim for claim in claims}
    dependent_claim_changed = any(
        tuple(claims_by_id[claim_id][key] for key in ("subject", "predicate", "object")) != fact
        for claim_id, fact in REQUIRED_CLAIMS.items()
    )
    approval_date_claim_changed = (
        tuple(claims_by_id[APPROVAL_DATE_CLAIM[0]][key] for key in ("subject", "predicate", "object"))
        != APPROVAL_DATE_CLAIM[1]
    )
    if dependent_claim_changed or approval_date_claim_changed:
        raise ValueError("The manually compared K03 claims changed")

    before_claims = approved_claims(claims, parse_time(BASELINE_AT))
    before_ids = {claim["id"] for claim in before_claims}
    if not set(REQUIRED_CLAIMS).issubset(before_ids) or APPROVAL_DATE_CLAIM[0] not in before_ids:
        raise ValueError("The baseline review view no longer includes all compared claims")
    before_answer = run_queries(reviewed_view(claims, before_claims))[QUESTION_KEY]
    before_selected = structured_rank(before_answer, question["question"], chunks)[:1]

    changed = copy.deepcopy(claims)
    changed_by_id = {claim["id"]: claim for claim in changed}
    changed_by_id["CL-003"]["decisions"].append({
        "at": RETRACTED_AT,
        "state": "retracted",
        "reviewer": "教学审核员丁",
        "reason": "反事实：复核发现适用设备依据不足，撤回该声明",
    })
    after_claims = approved_claims(changed, parse_time(RECHECK_AT))
    after_ids = {claim["id"] for claim in after_claims}
    after_answer = run_queries(reviewed_view(changed, after_claims))[QUESTION_KEY]

    # The nine authored chunks are deliberately left untouched. The exploratory
    # exact-ID/date weighting from evaluate.py makes K03 the visible stale hit.
    stale_text_top1 = lexical_rank(question["question"], chunks, exact_token_weight=2)[:1]
    after_selected = structured_rank(after_answer, question["question"], chunks)[:1]
    missing_dependencies = sorted(set(REQUIRED_CLAIMS) - after_ids)
    current_evidence = ["K03"] if not missing_dependencies and after_answer else []
    if (
        before_answer != ["PROC-07@r2"]
        or before_selected != ["K03"]
        or stale_text_top1 != ["K03"]
        or after_answer != []
        or after_selected != []
        or missing_dependencies != ["CL-003"]
        or current_evidence != []
    ):
        raise ValueError("The stale-index counterfactual no longer has the intended outcome")

    # A separate in-memory branch retracts only the source-reported approval
    # date. K03 does not state that date, and the fixed CQ-02 does not use it.
    date_changed = copy.deepcopy(claims)
    date_by_id = {claim["id"]: claim for claim in date_changed}
    date_by_id[APPROVAL_DATE_CLAIM[0]]["decisions"].append({
        "at": RETRACTED_AT,
        "state": "retracted",
        "reviewer": "教学审核员丁",
        "reason": "反事实：只撤回文档所载批准日期的声明",
    })
    date_approved = approved_claims(date_changed, parse_time(RECHECK_AT))
    date_ids = {claim["id"] for claim in date_approved}
    date_answer = run_queries(reviewed_view(date_changed, date_approved))[QUESTION_KEY]
    date_selected = structured_rank(date_answer, question["question"], chunks)[:1]
    date_missing_dependencies = sorted(set(REQUIRED_CLAIMS) - date_ids)
    date_current_evidence = ["K03"] if not date_missing_dependencies and date_answer else []
    if (
        APPROVAL_DATE_CLAIM[0] in date_ids
        or date_answer != ["PROC-07@r2"]
        or date_selected != ["K03"]
        or date_missing_dependencies != []
        or date_current_evidence != ["K03"]
    ):
        raise ValueError("Approval-date-only retraction should not invalidate K03 for CQ-02")

    return {
        "synthetic": True,
        "question_key": QUESTION_KEY,
        "business_on": questions["fixed_snapshot"],
        "k03_required_claim_ids": sorted(REQUIRED_CLAIMS),
        "baseline": {
            "known_at": BASELINE_AT,
            "graph_answer": before_answer,
            "structured_top1": before_selected,
            "k03_text_sha256": k03_text_sha256,
        },
        "after_review_retraction": {
            "retracted_claim_id": "CL-003",
            "retracted_at": RETRACTED_AT,
            "known_at": RECHECK_AT,
            "graph_answer": after_answer,
            "unchanged_index_exact_weighted_text_top1": stale_text_top1,
            "k03_text_current_flag": k03["current"],
            "k03_text_sha256": k03_text_sha256,
            "structured_top1": after_selected,
            "missing_k03_dependencies": missing_dependencies,
            "k03_eligible_for_current_answer": current_evidence,
            "answer_policy": "hold_for_review",
        },
        "approval_date_only_retraction": {
            "retracted_claim_id": APPROVAL_DATE_CLAIM[0],
            "retracted_at": RETRACTED_AT,
            "known_at": RECHECK_AT,
            "approval_date_claim_published": APPROVAL_DATE_CLAIM[0] in date_ids,
            "graph_answer": date_answer,
            "structured_top1": date_selected,
            "missing_k03_dependencies": date_missing_dependencies,
            "k03_eligible_for_current_answer": date_current_evidence,
        },
        "scope": "Two separate in-memory branches retract CL-003 or CL-007. K03 remains an authored text chunk, not a source document; the index is represented by the unchanged corpus. The three-claim dependency mapping is handwritten for the fixed CQ-02 and K03 wording. No real index refresh, cache invalidation, authorization, or LLM generation was tested.",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare with the saved report")
    parser.add_argument("--write", action="store_true", help="save the reviewed report")
    args = parser.parse_args()
    if args.check and args.write:
        parser.error("--check and --write are mutually exclusive")
    report = run()
    if args.check and read_json(RESULT) != report:
        raise SystemExit("Index-freshness report differs from the saved result")
    output = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    if args.write:
        temporary = RESULT.with_suffix(".json.tmp")
        temporary.write_text(output, encoding="utf-8")
        temporary.replace(RESULT)
    print(output, end="")


if __name__ == "__main__":
    main()
