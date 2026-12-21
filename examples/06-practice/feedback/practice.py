"""Rebuild the synthetic enterprise case from raw material and check one handoff at a time."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

from app.answer import draft, next_action
from app.compare import compare, check_comparison
from app.trail import trace, check_trace
from app.case import ROOT, Snapshot, read, request
from release.demo import exercise

RUNTIME = ROOT.parents[1] / "04-applications/ch20-runtime"


def replace(data, key, **fields):
    row = next(r for r in data["rows"] if r["id"] == key)
    row.update(fields)
    return row


def runtime(name):
    return json.loads(subprocess.check_output(
        [sys.executable, "-B", str(RUNTIME / name), "--check"], text=True, encoding="utf-8"
    ))


def model_tests():
    base = Snapshot(request())
    observations = {}
    for at in ("2030-04-05 15:00", "2030-04-05 17:00"):
        cut = Snapshot(request(), as_of=at)
        result = cut.support("supportA", "F17")
        observations[at] = [result["status"], len(cut.select("desk")),
                            len(cut.select("triage")), len(cut.select("cause", result="defect"))]
    second = []
    for stage in ("early", "checked", "setting"):
        data = request()
        if stage == "early":
            snap = Snapshot(data, as_of="2030-04-06 09:15")
        elif stage == "setting":
            replace(data, "R3", result="configuration").pop("issue")
            data["rows"] = [row for row in data["rows"] if row["id"] not in ("K28", "H2")]
            snap = Snapshot(data)
        else:
            snap = base
        result = snap.support("supportB", "F18")
        path = next((p for p in snap.paths if p["feedback"] == "F18"), None)
        if result["status"] == "recorded":
            other = snap.select("desk", text=snap.rows["F18"]["text"])
            if len(other) < 2:
                raise ValueError("Missing candidate")
            second.append("candidate")
        else:
            second.append(path["issue"] if path else result["status"])
    targets = []
    for action in ("original", "reverse", "missing"):
        data = request()
        if action == "reverse":
            data["rows"].reverse()
        if action == "missing":
            replace(data, "M1", state="withdrawn")
        mapping = Snapshot(data).mapping("P")
        targets.append(mapping["target"] if mapping else "manual")
    data = request()
    replace(data, "K17", state="pending")
    snap = Snapshot(data)
    pending = snap.support("supportA", "F17")
    if next_action(base.support("supportA", "F17"), lookup="empty",
                   approved=True, can_create=True) != "already_linked":
        raise ValueError("Existing link ignored")
    lookup = [next_action(pending, lookup=x, can_link=True, can_create=True) for x in
              ("ticket:" + snap.paths[0]["ticket"], "empty", "timeout", "denied")]
    if (next_action(pending, lookup="empty", can_create=True, approved=True) != "submit_for_creation"
            or next_action(pending, lookup="ticket:T8") != "no_permission"):
        raise ValueError("Grant or approval not checked")
    return {"U01": list(observations.values()), "U02": second, "U03": targets, "U04": lookup}


def coverage():
    results = {}
    for name in ("base", "missing_version", "not_selected", "restored"):
        data = request()
        if name == "missing_version":
            replace(data, "R2").pop("evidenceRevision")
        if name == "not_selected":
            data["rows"] = [row for row in data["rows"] if row["id"] != "R2"]
        snapshot = Snapshot(data)
        results[name] = snapshot.check()
        results[name]["F17"] = snapshot.support("supportA", "F17")["status"]
    return results


def action_tests():
    by_name = {r["scenario"]: r for r in runtime("replay.py")}
    # The desk only drafts. All four write-related cases use disposable chapter 20 targets.
    readonly = draft(Snapshot(request()), "supportA", "F17")
    lost = by_name["lost"]
    effect = ["read_only" if not readonly["sent"] else "sent",
              by_name["normal"]["tickets_added"], by_name["denied"]["tickets_added"],
              lost["tickets_added"], lost["events"][2], lost["events"][-1]]
    pairs = [[r["sample"], r["events"][-1], len(r["received"])]
             for r in runtime("check_scope.py")]
    return {"U05": effect, "U06": pairs}


def answer_tests():
    base = Snapshot(request())
    data = request()
    replace(data, "H2", state="withdrawn")
    u7 = [base.support("supportA", "F17")["status"],
          base.support("supportB", "F18")["status"],
          Snapshot(data).support("supportB", "F18")["status"],
          base.follow(), base.support("supportA", "F18")["status"]]
    if base.support("supportA", "F18").get("proof"):
        raise ValueError("Evidence disclosed across customers")
    other = request()
    other["rows"].extend([
        {**replace(other, "S1"), "id": "S3", "role": "test", "environment": "A2"},
        {**replace(other, "I3"), "id": "I5", "environment": "A2"},
        {**replace(other, "N1"), "id": "N5", "active": "I5", "environment": "A2"},
    ])
    u8 = [Snapshot(other).support("supportA", "F17")["status"]]
    for state in ("candidate", "withdrawn"):
        data = request()
        replace(data, "I3", state=state)
        u8.append(Snapshot(data).support("supportB", "F18")["status"])
    data = request()
    replace(data, "M1", state="withdrawn")
    u8.append(Snapshot(data).support("supportB", "F18")["status"])
    return {"U07": u7, "U08": u8}


def history():
    data = request()
    replace(data, "H2", actor="support")
    fields = read("mappings/fields.json")
    # On this variant only, the registered policy reached both services at 10:45.
    fields["policy"]["seen"] = "2030-04-08 10:45"
    results = []
    for effective, known in (("10:00", "11:00"), ("10:00", "10:30"), ("11:00", "11:00")):
        fields["policy"]["effective"] = "2030-04-08 " + effective
        snapshot = Snapshot(data, fields=fields, known_at="2030-04-08 " + known)
        results.append([snapshot.version, snapshot.support("supportB", "F18")["status"],
                        snapshot.follow()])
    results.append("sent" if snapshot.select("sent", ref="F18") else "no_record")
    return results


def release_tests():
    release = exercise()
    return {"U09": history(), "U10": [
        release["blocked"], release["cutover"]["policy"], release["restored"]["policy"],
        release["restored"]["A"], release["current"]["A"], release["journal_ids"][0]
    ]}


def unseen():
    snap = Snapshot(request("holdout"))
    return {"F61": snap.support("supportA", "F61")["status"],
            "F62": snap.support("supportB", "F62")["status"], "follow": snap.follow()}


def verify_coverage(actual):
    valid = {"targets": ["H2", "R2", "R3"], "conforms": True, "violations": [], "F17": "older"}
    if actual != {
        "base": valid, "restored": valid,
        "missing_version": {**valid, "violations": [["R2", "evidenceRevision"]],
                            "conforms": False, "F17": "manual"},
        "not_selected": {**valid, "targets": ["H2", "R3"], "F17": "recorded"},
    }:
        raise ValueError(actual)


def run(mode):
    if mode == "trace":
        return trace()
    if mode == "compare":
        return compare()
    if mode == "materials":
        data = request()
        return {"batch": data["batch"], "rows": len(data["rows"]), "as_of": data["as_of"],
                "sources": data["sources"]}
    if mode == "paths":
        snap = Snapshot(request())
        return {"links": snap.paths, "coverage": coverage(), "preprocess": snap.inferred_targets()}
    if mode == "answers":
        snap = Snapshot(request())
        return {"A": draft(snap, "supportA", "F17"), "B": draft(snap, "supportB", "F18"),
                "follow": snap.follow(), "sent": False}
    if mode == "release":
        return {"history": history(), "local_release": exercise()}
    if mode == "holdout":
        return {"holdout": unseen()}
    result = {}
    if mode in ("all", "model"):
        result.update(model_tests())
    if mode in ("all", "app"):
        result.update(action_tests())
        result.update(answer_tests())
    if mode == "all":
        result.update(release_tests())
        result["holdout"] = unseen()
    return result


def verify(mode, result):
    if mode == "trace":
        return check_trace(result)
    if mode == "compare":
        return check_comparison(result)
    expected = read("expected/acceptance.json")
    if mode == "materials":
        if result["rows"] != 26 or len(result["sources"]) != 14:
            raise ValueError(result)
        return
    if mode == "paths":
        verify_coverage(result["coverage"])
        if result["preprocess"] != {
            "none": {"R2_selected": False, "conforms": True, "paths": []},
            "rdfs": {"R2_selected": True, "conforms": False, "paths": ["evidenceRevision"]},
        }:
            raise ValueError(result["preprocess"])
        if result["links"] != [
            {"feedback": "F17", "finding": "R2", "evidence": "E2", "project": "P",
             "issue": "D4", "ticket": "T8", "receipt": "K17"},
            {"feedback": "F18", "finding": "R3", "evidence": "E3", "project": "P",
             "issue": "D4", "ticket": "T8", "receipt": "K28"}]:
            raise ValueError(result)
        return
    if mode == "answers":
        for role, status, proof in (("A", "older", ["I1", "N1"]),
                                   ("B", "verified", ["I3", "N2", "H2"])):
            internal = result[role]["internal"]
            if (internal["status"] != status or internal["proof"][-len(proof):] != proof
                    or result[role]["sent"]):
                raise ValueError(result)
        if result["follow"] != ["A1"]:
            raise ValueError(result)
        return
    if mode == "release":
        if result["history"] != expected["U09"] or result["local_release"]["blocked"] != "index_mismatch":
            raise ValueError(result)
        return
    keys = {"model": ["U01", "U02", "U03", "U04"], "app": ["U05", "U06", "U07", "U08"],
            "holdout": ["holdout"], "all": sorted(expected)}
    target = {key: expected[key] for key in keys[mode]}
    if result != target:
        raise ValueError({"expected": target, "observed": result})
    if mode == "all":
        for extra in ("materials", "paths", "answers", "release", "trace", "compare"):
            verify(extra, run(extra))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", nargs="?", default="all",
                        choices=["materials", "paths", "model", "answers", "app", "holdout", "release", "trace", "compare", "all"])
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--graph", type=Path, help="write the compiled teaching graph as Turtle to a new file")
    args = parser.parse_args()
    result = run(args.mode)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if args.check:
        verify(args.mode, result)
    if args.graph:
        with args.graph.open("x", encoding="utf-8") as output:
            output.write(Snapshot(request()).graph.serialize(format="turtle"))
