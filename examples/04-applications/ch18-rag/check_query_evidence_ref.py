"""Contrast a valid Q pointer with what empty CQ-04 rows actually support.

All answer objects are authored teaching inputs; no model is called. The
existing pointer checker is intentionally not a claim-support evaluator.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from generation_trial import inspect_answer, prepare


HERE = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[3]
SAVED = HERE / "query-evidence-ref-results.json"
JOB_ID = "CQ-04_recorded_procedures_for_EQ-18:structured"


def authored_answer(text: str, refs: list[str], abstain: bool) -> dict:
    return {
        "answer": text,
        "abstain": abstain,
        "uncertainty": "只针对本书当前合成图；未验证真实规程库覆盖范围。",
        "claims": [{"text": text, "evidence_refs": refs}],
    }


def report() -> dict:
    plan = prepare()
    matches = [job for job in plan["jobs"] if job["job_id"] == JOB_ID]
    if len(matches) != 1:
        raise AssertionError("Expected exactly one structured CQ-04 generation job")
    job = matches[0]
    supplied = json.loads(job["messages"][1]["content"])
    if (
        job["allowed_evidence_refs"] != ["Q"]
        or supplied["allowed_evidence_refs"] != ["Q"]
        or supplied["structured_query"] != {"ran": True, "rows": []}
        or supplied["text_chunks"] != []
    ):
        raise AssertionError("The empty CQ-04 query job no longer matches this example")

    examples = (
        (
            "bounded_empty_result",
            authored_answer(
                "在本书当前教学图中，未找到将 EQ-18 列为适用对象的规程修订版记录。",
                ["Q"],
                True,
            ),
            "作者判断：可用于限定描述当前所查图的空结果，不能证明现实中无规程。",
        ),
        (
            "unsupported_positive_with_valid_Q",
            authored_answer(
                "EQ-18 当前适用已批准的 PROC-07@r2。",
                ["Q"],
                False,
            ),
            "作者判断：Q 的行集为空，且 CQ-04 本身也不查批准和有效期；该引用不能支持这句话。",
        ),
        (
            "unavailable_chunk_pointer",
            authored_answer(
                "EQ-18 当前适用已批准的 PROC-07@r2。",
                ["K09"],
                False,
            ),
            "作者判断：K09 未提供给本次结构化查询任务，指针检查应拒绝；其内容也不支持该声明。",
        ),
    )
    cases = []
    for name, answer, author_reading in examples:
        check = inspect_answer(json.dumps(answer, ensure_ascii=False), ["Q"])
        if not (check["json_valid"] and check["schema_valid"]):
            raise AssertionError(f"Authored answer shape changed: {name}")
        cases.append({
            "case": name,
            "authored_answer": answer,
            "mechanical_check": check,
            "author_reading": author_reading,
        })
    if (
        [case["mechanical_check"]["pointer_valid"] for case in cases]
        != [True, True, False]
        or any(case["mechanical_check"]["semantic_support_checked"] for case in cases)
    ):
        raise AssertionError("Q-pointer and semantic-support boundaries changed")

    return {
        "synthetic": True,
        "model_called": False,
        "job_id": JOB_ID,
        "query_ref": "Q",
        "query_rows": supplied["structured_query"]["rows"],
        "supplied_chunk_ids": [],
        "cases": cases,
        "boundary": "Q means the rows of this one prewritten query in the selected teaching graph, not a document citation or a complete proof. A valid pointer says only that the label was supplied; the second authored claim conflicts with the empty rows and adds conditions CQ-04 does not test. Source coverage, query version, permissions and claim support still need separate review.",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare with the saved teaching result")
    parser.add_argument("--write", action="store_true", help="save the reviewed teaching result")
    args = parser.parse_args()
    if args.check and args.write:
        parser.error("--check and --write are mutually exclusive")

    result = report()
    if args.check and result != json.loads(SAVED.read_text(encoding="utf-8")):
        raise SystemExit("Q-reference contrast differs from the saved result")
    output = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.write:
        temporary = SAVED.with_suffix(".json.tmp")
        temporary.write_text(output, encoding="utf-8")
        temporary.replace(SAVED)
    print(output, end="")


if __name__ == "__main__":
    main()
