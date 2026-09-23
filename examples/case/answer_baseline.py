"""Answer the first competency questions by filtering the synthetic records.

This is deliberately a plain JSON baseline. It does not run an OWL reasoner,
SHACL validator, ontology service, or business authorization workflow.
"""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path


def effective_procedures(records: dict, asset_id: str, on_date: date) -> list[str]:
    """Return recorded, approved revisions effective on a case-calendar date."""
    return sorted(
        revision["id"]
        for revision in records["document_revisions"]
        if revision["applies_to_asset_id"] == asset_id
        and revision["status"] == "approved"
        and revision["effective_from"] is not None
        and date.fromisoformat(revision["effective_from"]) <= on_date
        and (
            revision["effective_until"] is None
            or on_date < date.fromisoformat(revision["effective_until"])
        )
    )


def main() -> None:
    records = json.loads(Path(__file__).with_name("records.json").read_text(encoding="utf-8"))
    snapshot = date.fromisoformat(records["snapshot_date"])

    project_assets = sorted(
        asset["id"] for asset in records["assets"] if asset["project_id"] == "PRJ-01"
    )

    selected_procedures = effective_procedures(records, "EQ-17", snapshot)

    open_work_orders = sorted(
        (
            {"id": order["id"], "assignee_id": order["assignee_id"]}
            for order in records["work_orders"]
            if order["asset_id"] == "EQ-17" and order["status"] == "open"
        ),
        key=lambda order: order["id"],
    )

    recorded_procedures_eq18 = sorted(
        revision["id"]
        for revision in records["document_revisions"]
        if revision["applies_to_asset_id"] == "EQ-18"
    )

    component_events = sorted(
        event["id"]
        for event in records["events"]
        if event["asset_id"] == "EQ-17"
        and event["component_id"] == "CMP-17"
        and event["occurred_on"] == "2026-03-04"
    )

    answers = {
        "CQ-01_project_assets": project_assets,
        "CQ-02_effective_procedures": selected_procedures,
        "CQ-03_open_work_orders": open_work_orders,
        "CQ-04_recorded_procedures_for_EQ-18": recorded_procedures_eq18,
        "CQ-05_component_events": component_events,
    }
    print(json.dumps(answers, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
