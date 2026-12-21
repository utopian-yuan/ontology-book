"""A local cutover exercise: stage two bundles, switch, reject a stale index, roll back."""
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from app.case import ROOT, Snapshot, read, request


FILES = ("model/terms.ttl", "queries/link.rq", "queries/follow.rq", "queries/retest.rq",
         "checks/shape.ttl", "app/case.py", "app/answer.py", "practice.py",
         "inputs/records.json", "mappings/fields.json", "app/trail.py", "app/compare.py",
         "queries/baseline.sql", "release/demo.py")


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def save(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def stage(folder, name, effective):
    target = folder / name
    target.mkdir()
    fields = read("mappings/fields.json")
    fields["policy"]["effective"] = effective
    save(target / "active.json", fields)
    save(target / "index.json", {"revision": name, "mapping": digest(target / "active.json")})
    manifest = {"id": name, "inputs": {f: digest(ROOT / f) for f in FILES},
                "config": digest(target / "active.json"), "index": digest(target / "index.json")}
    save(target / "release.json", manifest)


def activate(directory, name):
    target = directory / name
    manifest = load(target / "release.json")
    index = load(target / "index.json")
    if manifest["id"] != name or manifest["inputs"] != {f: digest(ROOT / f) for f in FILES}:
        raise ValueError("input_mismatch")
    if digest(target / "active.json") != manifest["config"]:
        raise ValueError("config_mismatch")
    if (index["revision"] != name or index["mapping"] != manifest["config"]
            or digest(target / "index.json") != manifest["index"]):
        raise ValueError("index_mismatch")
    # Switch a single local pointer, never roll the business journal back with it.
    save(directory / "pending.json", {"id": name})
    (directory / "pending.json").replace(directory / "current.json")


def observe(folder, include_journal=False):
    name = load(folder / "current.json")["id"]
    data = request()
    if include_journal:
        data["rows"].extend(load(folder / "journal.json"))
        data["as_of"] = "2030-04-08 10:50"
    # Independent variant: a service agent performed the retest.
    next(r for r in data["rows"] if r["id"] == "H2")["actor"] = "support"
    snapshot = Snapshot(data, fields=load(folder / name / "active.json"))
    a, b = snapshot.support("supportA", "F17"), snapshot.support("supportB", "F18")
    return {"bundle": name, "policy": snapshot.version, "A": a["status"], "B": b["status"],
            "follow": snapshot.follow(), "proof_A": a["proof"]}


def exercise():
    with TemporaryDirectory() as work:
        directory = Path(work)
        stage(directory, "first", "2030-04-08 11:00")
        stage(directory, "next", "2030-04-08 10:00")
        activate(directory, "first")
        baseline = observe(directory)
        index = directory / "next/index.json"
        original = index.read_bytes()
        index.write_bytes((directory / "first/index.json").read_bytes())
        try:
            activate(directory, "next")
        except ValueError as exc:
            failure = str(exc)
        else:
            raise ValueError("The stale index must prevent a cutover")
        blocked_observation = observe(directory)
        if blocked_observation != baseline:
            raise ValueError("Failed switch affected the running service")
        index.write_bytes(original)
        activate(directory, "next")
        after = observe(directory)
        addition = [
            {"id": "I4", "source": "install", "environment": "A1", "product": 12,
             "build": 56, "result": "ok", "at": "2030-04-08 10:40",
             "seen": "2030-04-08 10:41", "state": "approved"},
            {"id": "N4", "source": "inventory", "environment": "A1", "product": 12,
             "active": "I4", "at": "2030-04-08 10:45",
             "seen": "2030-04-08 10:45", "state": "approved"},
        ]
        journal = directory / "journal.json"
        save(journal, addition)
        new_state = observe(directory, True)
        old_hash = digest(journal)
        activate(directory, "first")
        frozen, live = observe(directory), observe(directory, True)
        if (baseline != frozen or digest(journal) != old_hash
                or after["follow"] != ["A1", "B1"] or live["follow"] != ["A1"]
                or new_state["A"] != "installed" or live["proof_A"][-2:] != ["I4", "N4"]
                or new_state["A"] != live["A"] or new_state["follow"] != ["A1", "B1"]
                or after["B"] != "installed" or live["B"] != "verified"):
            raise ValueError("Rollback changed business history or did not restore the original policy")
        return {"baseline": baseline, "blocked": failure, "cutover": after,
                "with_journal": new_state, "restored": frozen, "current": live,
                "first_failure_response": blocked_observation,
                "manifests": [load(directory / n / "release.json") for n in ("first", "next")],
                "new_business": addition, "journal_unchanged": old_hash == digest(journal),
                "journal_ids": [r["id"] for r in load(journal)]}
