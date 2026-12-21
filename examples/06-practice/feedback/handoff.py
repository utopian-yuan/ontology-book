"""Repeatable maintainer tests, including a renamed source field and a missing owner."""
import argparse
from copy import deepcopy
import json

from rdflib import Graph, RDF, RDFS

from app.case import F, ROOT, Snapshot, request
from app.compare import row, sql_answers
from issue import envelopes


def normalize_change(payload, *, on_duty=None):
    """Translate only the approved alias, keep the original, isolate disagreement."""
    data = deepcopy(payload)
    missing, conflict = [], []
    for record in data["rows"]:
        if record["source"] not in ("material", "cause") or "attachmentVersion" not in record:
            continue
        current = record.get("evidenceRevision")
        extra = record.pop("attachmentVersion")
        if current and current != extra:
            conflict.append(record["id"])
        elif not current:
            if not on_duty:
                missing.append(record["id"])
            else:
                record["evidenceRevision"] = extra
    if conflict or missing:
        return {"publish": False, "conflicts": conflict, "await_owner": missing}
    return {"publish": True, "checked_by": on_duty, "responses": readings(Snapshot(data))}


def readings(snap):
    return [snap.support("supportA", "F17")["status"],
            snap.support("supportB", "F18")["status"], snap.follow()]


def trial():
    before = Snapshot(request())
    renamed = request()
    item = row(renamed, "R3")
    item["attachmentVersion"] = item.pop("evidenceRevision")
    old_client = Snapshot(renamed)
    two_names = deepcopy(renamed)
    row(two_names, "R3")["evidenceRevision"] = "v1"
    mismatch = deepcopy(two_names)
    row(mismatch, "R3")["attachmentVersion"] = "v2"
    records = {
        "before": readings(before), "unchanged_client": readings(old_client),
        "observed_queue": old_client.manual_queue(), "check": old_client.check(),
        "unattended": normalize_change(renamed), "deputy": normalize_change(renamed, on_duty="designated"),
        "both_names": normalize_change(two_names), "disagree": normalize_change(mismatch, on_duty="designated")
    }
    if "evidenceRevision" in row(renamed, "R3"):
        raise ValueError("Source was mutated")
    terms = Graph().parse(ROOT / "model/terms.ttl")
    terms.remove((F.ExportFeedback, RDFS.subClassOf, F.Feedback))
    after = Snapshot(request(), terms=terms)
    def types(snap):
        return [(snap.base.F17, RDF.type, cls) in snap.graph for cls in (F.ExportFeedback, F.Feedback)]
    # When a class rule is intentionally removed, it is unsafe to trust an empty result.
    rows = {"before": types(before), "after": types(after), "F17_retained": "F17" in after.rows,
            "link_rows_before_after": [len(before.paths), len(after.paths)]}
    times = request()
    row(times, "H2")["at"] = row(times, "I3")["at"]
    same_time = [readings(Snapshot(times)), sql_answers(times)]
    late = request()
    row(late, "H2")["seen"] = "2030-04-08 10:31"
    history = [readings(Snapshot(late)), readings(Snapshot(late, known_at="2030-04-08 11:00"))]
    transfer = request()
    duplicate = row(transfer, "I3")
    # Same build, but a later, different installation. A retest is tied to an installation.
    transfer["rows"].extend([
        {**duplicate, "id": "I6", "at": "2030-04-08 10:11", "seen": "2030-04-08 10:11"},
        {**row(transfer, "N2"), "id": "N6", "active": "I6",
         "at": "2030-04-08 10:23", "seen": "2030-04-08 10:23"},
    ])
    refused = []
    for fn in (before.follow, before.manual_queue):
        try:
            fn("supportA")
        except PermissionError:
            refused.append(fn.__name__)
    staged = {}
    for no, documents in envelopes():
        if no != "06":  # The new project has its own keys and is tested in the holdout exercise.
            snap = Snapshot(json.loads(documents["records.json"]))
            staged[no] = readings(snap) if no in ("04", "05") else [
                snap.support("supportA" if no != "03" else "supportB", "F17" if no != "03" else "F18")["status"]
            ]
    return {"envelopes": staged, "field_change": records, "classification": rows, "same_minute": same_time,
            "late_H2": history, "reinstalled": readings(Snapshot(transfer)), "denied": refused}


def verify(output):
    valid = ["older", "verified", ["A1"]]
    open_case = ["older", "installed", ["A1", "B1"]]
    if output["envelopes"] != {
        "01": ["recorded"], "02": ["confirmed"], "03": ["recorded"],
        "04": ["deployment_unknown", "deployment_unknown", ["A1", "B1"]], "05": valid,
    }:
        raise ValueError(output["envelopes"])
    obs = output["field_change"]
    if (obs["before"] != valid or obs["unchanged_client"] != ["older", "manual", ["A1"]]
            or obs["observed_queue"] != {"F18": "verify"} or obs["check"]["conforms"]
            or obs["check"]["violations"] != [["R3", "evidenceRevision"]]
            or obs["unattended"]["publish"] or obs["unattended"]["await_owner"] != ["R3"]
            or obs["deputy"]["responses"] != valid or obs["both_names"]["responses"] != valid
            or obs["disagree"]["publish"] or obs["disagree"]["conflicts"] != ["R3"]):
        raise ValueError(obs)
    if (output["classification"] != {"before": [True, True], "after": [True, False],
                                      "F17_retained": True, "link_rows_before_after": [2, 0]}
            or output["same_minute"] != [open_case, open_case]
            or output["late_H2"] != [open_case, valid] or output["reinstalled"] != open_case
            or output["denied"] != ["follow", "manual_queue"]):
        raise ValueError(output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    result = trial()
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if args.check:
        verify(result)
