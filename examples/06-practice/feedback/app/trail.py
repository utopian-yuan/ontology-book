"""Evidence visible to a fixed selector. Nothing here is a language-model response."""
from hashlib import sha256
from .case import Snapshot, read, request
from .answer import draft


def candidates(line, mapping):
    """Use product-scoped terms for recall only. A symptom never identifies a cause."""
    if line in ("导不出来", "导出无响应"):
        return ["表格导出", "文档导出"]
    return [k for k, phrases in mapping["aliases"].items() if line in phrases]


def context(snap: Snapshot, role, key):
    """Return an internal trace for one permitted question, never all rows of a graph."""
    evidence = snap.support(role, key)
    if evidence["status"] == "out_of_scope":
        return {"blocked": "out_of_scope"}
    raw = snap.rows[key]
    # C. Exact text and directly attached material, without traversing technical links.
    pieces = [raw] + sorted(snap.select("material", ref=key), key=lambda r: r["id"])
    visible = [[r["id"], r.get("text", r.get("note"))] for r in pieces]
    # D and E have the same snapshot, permitted records and reachable candidate paths.
    ids = [p for p in snap.paths if p["feedback"] == key]
    links = []
    for p in ids:
        for publication in snap.select("release", project=p["project"], issue=p["issue"]):
            links.append([key, p["issue"], p["ticket"], publication["id"]])
    graph_id = sha256("\n".join(sorted(snap.graph.serialize(format="nt").splitlines())).encode()).hexdigest()
    proof = [snap.rows[i] for i in evidence["proof"]]
    groups = {
        "归因": ["material", "cause"], "工单关联": ["work", "link"],
        "发布": ["mapping", "release"], "安装": ["install", "inventory"], "复测": ["retest"]
    }
    claims = {label: [r["id"] for r in proof if r["source"] in types]
              for label, types in groups.items()}
    return {"C": visible, "D": {"paths": links, "graph": graph_id},
            "E": {"paths": links, "graph": graph_id, "references": claims,
                  "status": evidence["status"], "policy": snap.version},
            "draft": draft(snap, role, key)["draft"], "sent": False}


def trace():
    fields = read("mappings/fields.json")
    lines = ["导不出来", "导出无响应", "含附表，表格导出无响应", "勾选含附表，导出表格文件"]
    base = Snapshot(request())
    changes = {}
    for name in ("inverse", "wrong_direction", "missing_source", "withdrawal",
                 "different_environment", "wrong_step", "test_failed", "early_test",
                 "wrong_build", "no_service", "not_approved", "late", "same_minute", "install_pending"):
        data = request()
        rows = {r["id"]: r for r in data["rows"]}
        if name == "inverse":
            rows["T8"].update(relation="被工单跟踪", subject="issue")
        elif name == "wrong_direction":
            rows["T8"]["subject"] = "issue"
        elif name == "missing_source":
            del rows["I3"]["source"]
        elif name == "withdrawal":
            rows["R3"]["state"] = "withdrawn"
        elif name == "different_environment":
            rows["H2"]["environment"] = "A1"
        elif name == "wrong_step":
            rows["H2"]["step"] = "PDF"
        elif name == "test_failed":
            rows["H2"]["result"] = "fail"
        elif name == "early_test":
            rows["H2"]["at"] = "2030-04-08 09:29"
        elif name == "same_minute":
            rows["H2"]["at"] = rows["I3"]["at"]
        elif name == "install_pending":
            rows["I3"]["state"] = "candidate"
        elif name == "wrong_build":
            rows["H2"]["build"] = 55
        elif name == "no_service":
            rows["S2"]["until"] = "2030-04-08 10:30"
        elif name == "not_approved":
            rows["H2"]["state"] = "candidate"
        elif name == "late":
            rows["H2"]["seen"] = "2030-04-08 10:31"
        snap = Snapshot(data)
        changes[name] = {"supportB": snap.support("supportB", "F18")["status"],
                         "follow": snap.follow(), "internal_handoff": snap.manual_queue(),
                         "discarded": snap.discarded}
    return {"method": "fixed", "model": None, "terms": {line: candidates(line, fields) for line in lines},
            "A": context(base, "supportA", "F17"), "B": context(base, "supportB", "F18"),
            "denied": context(base, "supportA", "F18"), "changes": changes}


def check_trace(data):
    if (data["model"] is not None or data["denied"] != {"blocked": "out_of_scope"}
            or list(data["terms"].values()) != [["表格导出", "文档导出"]] * 2 + [["XLSX+附表"]] * 2):
        raise ValueError(data)
    for name, key, forbidden, refs in (("A", "F17", ("F18", "H2", "B1", "C502"), []),
                                       ("B", "F18", ("F17", "I1", "A1", "C501"), ["H2"])):
        out = data[name]
        if (out["D"]["paths"] != [[key, "D4", "T8", "V8"]] or out["E"]["paths"] != out["D"]["paths"]
                or out["D"]["graph"] != out["E"]["graph"] or out["sent"]
                or out["E"]["references"]["复测"] != refs
                or any(token in str(out) for token in forbidden)):
            raise ValueError(name)
    expected = {"inverse": "verified", "wrong_direction": "confirmed",
                "missing_source": "deployment_unknown", "withdrawal": "recorded",
                "different_environment": "installed", "wrong_step": "installed",
                "test_failed": "retest_failed", "early_test": "installed",
                "wrong_build": "installed", "no_service": "out_of_scope",
                "not_approved": "installed", "late": "installed", "same_minute": "installed",
                "install_pending": "deployment_unknown"}
    results = data["changes"]
    if expected != {k: v["supportB"] for k, v in results.items()}:
        raise ValueError(results)
    for name, row in results.items():
        expected_follow = ["A1"] if name in ("inverse", "withdrawal", "no_service") else ["A1", "B1"]
        if row["follow"] != expected_follow:
            raise ValueError((name, row["follow"]))
    if results["withdrawal"]["internal_handoff"] != {"F18": "triage"}:
        raise ValueError("Missing triage item")
    if results["missing_source"]["discarded"] != {"I3": "missing_source"}:
        raise ValueError("Missing source accepted")
