"""Compare synthetic pressure records without collapsing magnitude and meaning."""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[3]
SAVED = HERE / "measurement-results.json"
TO_PASCAL = {"MPa": Decimal("1000000"), "kPa": Decimal("1000")}


def normalized(record: dict) -> dict:
    unit = record.get("unit")
    if unit not in TO_PASCAL:
        return {"id": record["id"], "status": "missing_or_unrecognized_unit"}
    try:
        pascals = Decimal(record["value"]) * TO_PASCAL[unit]
    except InvalidOperation as exc:
        raise ValueError(f"Non-numeric value: {record['id']}") from exc
    result = {
        "id": record["id"],
        "status": "normalized",
        "pascals": format(pascals.normalize(), "f"),
    }
    if record["role"] == "observation":
        observed = datetime.fromisoformat(record["observed_at"])
        if observed.tzinfo is None:
            raise ValueError(f"Observation time lacks timezone: {record['id']}")
        result["observed_utc"] = observed.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")
    return result


def compare(left: dict, right: dict, normalized_by_id: dict) -> dict:
    left_value = normalized_by_id[left["id"]]
    right_value = normalized_by_id[right["id"]]
    if left_value["status"] != "normalized" or right_value["status"] != "normalized":
        return {
            "pair": [left["id"], right["id"]],
            "same_magnitude": None,
            "same_reading_candidate": False,
            "reason": "missing_or_unrecognized_unit",
        }
    same_magnitude = left_value["pascals"] == right_value["pascals"]
    if left["role"] != "observation" or right["role"] != "observation":
        reason = "specification_is_not_observation"
    elif left["asset_id"] != right["asset_id"] or left["quantity_kind"] != right["quantity_kind"]:
        reason = "different_feature_or_quantity_kind"
    elif left_value["observed_utc"] != right_value["observed_utc"]:
        reason = "different_observation_time"
    elif not same_magnitude:
        reason = "different_magnitude"
    else:
        reason = "same_context_and_magnitude_requires_source_review"
    return {
        "pair": [left["id"], right["id"]],
        "same_magnitude": same_magnitude,
        "same_reading_candidate": reason == "same_context_and_magnitude_requires_source_review",
        "reason": reason,
    }


def report() -> dict:
    fixture = json.loads((HERE / "measurement-records.json").read_text(encoding="utf-8"))
    records = {item["id"]: item for item in fixture["records"]}
    expected_ids = {"READ-MPA", "READ-KPA", "DESIGN-MPA", "READ-LATER", "READ-NO-UNIT"}
    if fixture["synthetic"] is not True or set(records) != expected_ids or len(fixture["records"]) != len(records):
        raise ValueError("Unexpected measurement teaching fixture")
    normalized_rows = [normalized(item) for item in fixture["records"]]
    values = {item["id"]: item for item in normalized_rows}
    pairs = [
        compare(records["READ-MPA"], records[other], values)
        for other in ["READ-KPA", "DESIGN-MPA", "READ-LATER", "READ-NO-UNIT"]
    ]
    if (
        values["READ-MPA"]["pascals"] != "2500000"
        or values["READ-KPA"]["pascals"] != "2500000"
        or values["READ-MPA"]["observed_utc"] != values["READ-KPA"]["observed_utc"]
        or [item["reason"] for item in pairs] != [
            "same_context_and_magnitude_requires_source_review",
            "specification_is_not_observation",
            "different_observation_time",
            "missing_or_unrecognized_unit",
        ]
    ):
        raise ValueError("Measurement scenarios differ from the teaching expectation")
    return {
        "synthetic": True,
        "normalized_to_pascal": normalized_rows,
        "comparisons": pairs,
        "same_record_identity_proven": False,
        "boundary": "数值与时间归一只形成复核候选，不能证明两条来源记录属于同一次真实测量；本例没有导入 QUDT 或 SOSA/SSN 本体。",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare with saved teaching result")
    parser.add_argument("--write", action="store_true", help="update saved teaching result")
    args = parser.parse_args()
    if args.check and args.write:
        parser.error("--check and --write are mutually exclusive")
    result = report()
    if args.check and result != json.loads(SAVED.read_text(encoding="utf-8")):
        raise SystemExit("Measurement semantics differ from the saved result")
    output = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.write:
        temporary = SAVED.with_suffix(".json.tmp")
        temporary.write_text(output, encoding="utf-8")
        temporary.replace(SAVED)
    print(output, end="")


if __name__ == "__main__":
    main()
