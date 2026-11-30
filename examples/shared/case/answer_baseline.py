"""Answer the first competency questions by filtering the synthetic records.

This is deliberately a plain JSON baseline. It does not run an OWL reasoner,
SHACL validator, ontology service, or business authorization workflow.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from datetime import date
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[3]
RECORDS_PATH = HERE / "records.json"
CQ02_EXPLANATION_PATH = HERE / "cq02-explanation.json"
ALL_EXPLANATIONS_PATH = HERE / "cq-explanations.json"


def revision_decision(revision: dict, asset_id: str, on_date: date) -> dict:
    """Explain the same four predicates used by the plain JSON CQ-02 answer."""
    start = revision["effective_from"]
    end = revision["effective_until"]
    checks = {
        "asset_matches": revision["applies_to_asset_id"] == asset_id,
        "status_is_approved": revision["status"] == "approved",
        "effective_from_reached": start is not None and date.fromisoformat(start) <= on_date,
        "before_effective_until": end is None or on_date < date.fromisoformat(end),
    }
    reasons = []
    if not checks["asset_matches"]:
        reasons.append("other_asset")
    if not checks["status_is_approved"]:
        reasons.append("status_not_approved")
    if not checks["effective_from_reached"]:
        reasons.append("effective_from_missing" if start is None else "not_yet_effective")
    if not checks["before_effective_until"]:
        reasons.append("effective_until_reached")
    return {"checks": checks, "selected": not reasons, "exclusion_reasons": reasons}


def effective_procedures(records: dict, asset_id: str, on_date: date) -> list[str]:
    """Return recorded, approved revisions effective on a case-calendar date."""
    return sorted(
        revision["id"]
        for revision in records["document_revisions"]
        if revision_decision(revision, asset_id, on_date)["selected"]
    )


def explain_cq02(records: dict, asset_id: str, on_date: date, source_sha256: str) -> dict:
    rows = []
    for index, revision in enumerate(records["document_revisions"]):
        rows.append(
            {
                "source_ref": f"records.json#/document_revisions/{index}",
                "revision_id": revision["id"],
                "source_fields": {
                    key: revision[key]
                    for key in (
                        "applies_to_asset_id",
                        "status",
                        "approved_at",
                        "effective_from",
                        "effective_until",
                    )
                },
                **revision_decision(revision, asset_id, on_date),
            }
        )
    answer = sorted(row["revision_id"] for row in rows if row["selected"])
    return {
        "synthetic": records.get("synthetic") is True,
        "question": "CQ-02",
        "source_file": "examples/shared/case/records.json",
        "source_sha256": source_sha256,
        "asset_id": asset_id,
        "on_date": on_date.isoformat(),
        "date_policy": records["date_policy"],
        "unused_for_selection": ["approved_at"],
        "rows": rows,
        "answer": answer,
        "evidence_limit": "JSON 记录位置仅指向教学输入，不构成原始业务来源或真实批准证明",
    }


def row_decision(checks: dict[str, bool]) -> dict:
    """Keep the selection reasons beside each synthetic input record."""
    failed = [f"{name}=false" for name, passed in checks.items() if not passed]
    return {"checks": checks, "selected": not failed, "exclusion_reasons": failed}


def explain_all(records: dict, source_sha256: str) -> dict:
    """Show the five answers and the exact rows and fields used to obtain them."""
    snapshot = date.fromisoformat(records["snapshot_date"])

    asset_rows = []
    for index, asset in enumerate(records["assets"]):
        asset_rows.append({
            "source_ref": f"records.json#/assets/{index}",
            "asset_id": asset["id"],
            "source_fields": {"project_id": asset["project_id"]},
            **row_decision({"project_matches": asset["project_id"] == "PRJ-01"}),
        })

    order_rows = []
    for index, order in enumerate(records["work_orders"]):
        order_rows.append({
            "source_ref": f"records.json#/work_orders/{index}",
            "work_order_id": order["id"],
            "source_fields": {
                "asset_id": order["asset_id"],
                "status": order["status"],
                "assignee_id": order["assignee_id"],
            },
            **row_decision({
                "asset_matches": order["asset_id"] == "EQ-17",
                "status_is_open": order["status"] == "open",
            }),
        })

    revision_rows = []
    for index, revision in enumerate(records["document_revisions"]):
        revision_rows.append({
            "source_ref": f"records.json#/document_revisions/{index}",
            "revision_id": revision["id"],
            "source_fields": {"applies_to_asset_id": revision["applies_to_asset_id"]},
            **row_decision({"asset_matches": revision["applies_to_asset_id"] == "EQ-18"}),
        })

    event_rows = []
    for index, event in enumerate(records["events"]):
        event_rows.append({
            "source_ref": f"records.json#/events/{index}",
            "event_id": event["id"],
            "source_fields": {
                "type": event["type"],
                "asset_id": event["asset_id"],
                "component_id": event["component_id"],
                "occurred_on": event["occurred_on"],
            },
            **row_decision({
                "type_is_component_replacement": event["type"] == "component_replacement",
                "asset_matches": event["asset_id"] == "EQ-17",
                "component_matches": event["component_id"] == "CMP-17",
                "date_matches": event["occurred_on"] == "2026-03-04",
            }),
        })

    questions = {
        "CQ-01": {
            "project_id": "PRJ-01",
            "scanned_collection": "assets",
            "rows": asset_rows,
            "answer": sorted(row["asset_id"] for row in asset_rows if row["selected"]),
            "limit": "本题只扫描教学快照的设备数组，不把部件数组当作设备清单",
        },
        "CQ-02": explain_cq02(records, "EQ-17", snapshot, source_sha256),
        "CQ-03": {
            "asset_id": "EQ-17",
            "status_policy": "当前快照只有 open 和 closed，暂以 open 表示未关闭",
            "rows": order_rows,
            "answer": sorted(
                (
                    {"id": row["work_order_id"], "assignee_id": row["source_fields"]["assignee_id"]}
                    for row in order_rows if row["selected"]
                ),
                key=lambda order: order["id"],
            ),
            "unchecked": ["负责人身份与任务授权尚未核验"],
        },
        "CQ-04": {
            "asset_id": "EQ-18",
            "question_scope": "只检查当前快照是否记录修订版指向目标设备的关系，不筛状态和日期",
            "unused_for_selection": ["status", "effective_from", "effective_until"],
            "rows": revision_rows,
            "answer": sorted(row["revision_id"] for row in revision_rows if row["selected"]),
            "limit": "空答案不能证明现实中不存在规程；非空答案也不能证明已批准且在查询日生效",
        },
        "CQ-05": {
            "asset_id": "EQ-17",
            "component_id": "CMP-17",
            "occurred_on": "2026-03-04",
            "required_event_type": "component_replacement",
            "rows": event_rows,
            "answer": sorted(row["event_id"] for row in event_rows if row["selected"]),
            "limit": "本题只问记录了哪个部件更换事件，不判断是否获准创建复核任务",
        },
    }
    return {
        "synthetic": records.get("synthetic") is True,
        "source_file": "examples/shared/case/records.json",
        "source_sha256": source_sha256,
        "snapshot_date": snapshot.isoformat(),
        "questions": questions,
        "evidence_limit": "JSON 记录位置只指向作者编写的教学资料，不构成原始业务来源",
    }


def answers_from_report(report: dict) -> dict:
    questions = report["questions"]
    return {
        "CQ-01_project_assets": questions["CQ-01"]["answer"],
        "CQ-02_effective_procedures": questions["CQ-02"]["answer"],
        "CQ-03_open_work_orders": questions["CQ-03"]["answer"],
        "CQ-04_recorded_procedures_for_EQ-18": questions["CQ-04"]["answer"],
        "CQ-05_component_events": questions["CQ-05"]["answer"],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    explanation_mode = parser.add_mutually_exclusive_group()
    explanation_mode.add_argument("--explain-cq02", action="store_true", help="show each revision's CQ-02 decision")
    explanation_mode.add_argument("--explain-all", action="store_true", help="show row-level decisions for all five questions")
    parser.add_argument("--check", action="store_true", help="compare the selected explanation with its saved report")
    args = parser.parse_args()
    if args.check and not (args.explain_cq02 or args.explain_all):
        parser.error("--check requires --explain-cq02 or --explain-all")

    source_bytes = RECORDS_PATH.read_bytes()
    records = json.loads(source_bytes)
    source_sha256 = hashlib.sha256(source_bytes).hexdigest()

    if args.explain_cq02:
        explanation = explain_cq02(
            records, "EQ-17", date.fromisoformat(records["snapshot_date"]), source_sha256
        )
        if args.check and explanation != json.loads(CQ02_EXPLANATION_PATH.read_text(encoding="utf-8")):
            raise SystemExit("CQ-02 explanation differs from the saved report")
        print(json.dumps(explanation, ensure_ascii=False, indent=2))
        return

    report = explain_all(records, source_sha256)
    if args.explain_all:
        if args.check and report != json.loads(ALL_EXPLANATIONS_PATH.read_text(encoding="utf-8")):
            raise SystemExit("Five-question explanation differs from the saved report")
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return

    print(json.dumps(answers_from_report(report), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
