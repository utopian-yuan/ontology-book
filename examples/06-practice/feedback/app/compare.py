"""Small reference query and one isolated maintenance exercise, no measured labor costs."""
import sqlite3
from .case import ROOT, Snapshot, read, request


def sql_answers(data, desk_support=False, eng_support=False):
    # Both SQL consumers can use one view. We vary the two settings only for the maintenance test.
    statement = (ROOT / "queries/baseline.sql").read_text(encoding="utf-8")
    fields = ("id", "source", "project", "account", "environment", "role", "until", "at",
              "result", "ref", "issue", "step", "evidence", "evidenceRevision", "ticket",
              "relation", "subject", "product", "version", "build", "active", "deployment",
              "actor", "old_build", "new_build")
    connection = sqlite3.connect(":memory:")
    try:
        connection.execute("CREATE TABLE source (" + ",".join(fields) + ", PRIMARY KEY(id))")
        for row in data["rows"]:
            if row["at"] > data["as_of"] or row["seen"] > data["as_of"] or row["state"] != "approved":
                continue
            builds = row.get("builds", {})
            item = dict(row, old_build=builds.get("V2"), new_build=builds.get("V2.1"))
            connection.execute("INSERT INTO source VALUES(" + ",".join("?" for key in fields) + ")",
                               [item.get(key) for key in fields])

        def query(role, allow):
            params = {"account": data["roles"][role] if role in ("supportA", "supportB") else None,
                      "project": data["roles"][role] if role == "engineer" else None,
                      "allow_support": int(allow), "as_of": data["as_of"]}
            rows = connection.execute(statement, params).fetchall()
            if len(rows) != len({r[0] for r in rows}):
                raise ValueError("Manual review required for ambiguous paths")
            return rows
        desk = []
        for role, key in (("supportA", "F17"), ("supportB", "F18")):
            results = query(role, desk_support)
            if len(results) != 1 or results[0][0] != key:
                raise ValueError("This view needs exactly one eligible feedback per desk")
            desk.append(results[0][2])
        return desk + [sorted({env for _, env, status in query("engineer", eng_support)
                               if status in ("older", "deployment_unknown", "installed", "retest_failed")})]
    finally:
        connection.close()


def shared(data, fields):
    snap = Snapshot(data, fields=fields)
    return [snap.support("supportA", "F17")["status"],
            snap.support("supportB", "F18")["status"], snap.follow()]


def row(data, key):
    return next(r for r in data["rows"] if r["id"] == key)


def compare():
    out = {}
    mappings = read("mappings/fields.json")
    for name in ("original", "no_test", "different_environment", "reversed", "pending_install",
                 "failed_test", "inverse"):
        data = request()
        if name == "no_test":
            row(data, "H2")["state"] = "withdrawn"
        elif name == "different_environment":
            row(data, "H2")["environment"] = "A1"
        elif name == "reversed":
            data["rows"].reverse()
        elif name == "pending_install":
            row(data, "I3")["state"] = "candidate"
        elif name == "failed_test":
            row(data, "H2")["result"] = "fail"
        elif name == "inverse":
            row(data, "T8").update(subject="issue", relation="被工单跟踪")
        out[name] = {"B": sql_answers(data), "E": shared(data, mappings)}
    # r1 permits support to retest; r2 requires a customer. Only the adoption of r2 changes.
    data = request()
    row(data, "H2")["actor"] = "support"
    old = read("mappings/fields.json")
    old["policy"]["effective"] = "2030-04-08 11:00"
    out["change"] = {
        "both_old": sql_answers(data, True, True),
        "one_missed": sql_answers(data, False, True),
        "both_fixed": sql_answers(data),
        "shared_old": shared(data, old),
        "shared_new": shared(data, mappings)
    }
    return out


def check_comparison(obs):
    old = ["older", "verified", ["A1"]]
    new = ["older", "installed", ["A1", "B1"]]
    variants = {"original": old, "no_test": new, "different_environment": new, "reversed": old,
                "pending_install": ["older", "deployment_unknown", ["A1", "B1"]],
                "failed_test": ["older", "retest_failed", ["A1", "B1"]], "inverse": old}
    expected = {k: {"B": v, "E": v} for k, v in variants.items()}
    expected["change"] = {"both_old": old, "one_missed": ["older", "installed", ["A1"]],
                          "both_fixed": new, "shared_old": old, "shared_new": new}
    if obs != expected:
        raise ValueError(obs)
