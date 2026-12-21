"""Compile one batch. Graph identifiers are scoped to the batch. No service calls."""
from __future__ import annotations

from datetime import datetime
import json
from pathlib import Path

from rdflib import Graph, Literal, Namespace, RDF, RDFS, URIRef
from rdflib.namespace import SH
from pyshacl import validate

ROOT = Path(__file__).resolve().parents[1]
F = Namespace("https://example.org/feedback/")


def read(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def request(batch="inputs"):
    if batch not in ("inputs", "holdout"):
        raise ValueError(batch)
    return read(f"{batch}/records.json")


def only(rows):
    return rows[0] if len(rows) == 1 else None


def policy(fields, as_of, known_at):
    entry = fields["policy"]
    if entry["effective"] <= as_of and entry["seen"] <= known_at:
        return "r2"
    return "r1"


def direction(fields, relation, left, right):
    """Recognize only explicitly mapped names and endpoint types."""
    rule = fields["relations"].get(relation)
    if not rule or (rule["from"], rule["to"]) != (left[0], right[0]):
        return None
    return (right[1], left[1]) if rule["reverse"] else (left[1], right[1])


def moment(value):
    parsed = datetime.strptime(value, "%Y-%m-%d %H:%M")
    if parsed.strftime("%Y-%m-%d %H:%M") != value:
        raise ValueError("Use zero-padded dates and times in the batch timezone")
    return value


class Snapshot:
    """One service-side snapshot, never the text handed to an end user."""

    def __init__(self, data, *, as_of=None, known_at=None, fields=None, terms=None):
        if not data.get("synthetic") or data["timezone"] != "+08:00":
            raise ValueError("This exercise takes only its synthetic Beijing-time inputs")
        self.batch = data["batch"]
        self.roles = data["roles"]
        self.as_of = moment(as_of or data["as_of"])
        self.known_at = moment(known_at or self.as_of)
        self.fields = fields if fields is not None else read("mappings/fields.json")
        self.version = policy(self.fields, self.as_of, self.known_at)
        self.base = Namespace(str(F) + self.batch + "/")
        self.rows, self.discarded = {}, {}
        self.graph = Graph().parse(ROOT / "model/terms.ttl") if terms is None else Graph() + terms
        self.graph.bind("r", self.base)
        seen = set()
        for row in data["rows"]:
            key, src = row["id"], row.get("source")
            if not src:
                self.discarded[key] = "missing_source"
                if key in seen:
                    raise ValueError("Duplicate key without a source")
                seen.add(key)
                continue
            if key in seen or src not in data["sources"]:
                raise ValueError(f"Duplicate key in batch or unknown source: {key}")
            seen.add(key)
            if moment(row["at"]) > self.as_of or moment(row["seen"]) > self.known_at:
                continue
            if row["state"] != "approved":
                self.discarded[key] = row["state"]
                continue
            self.rows[key] = row
            self.add_row(row)
        # One documented rule for this small graph, not a general RDFS reasoner.
        for cls, parent in list(self.graph.subject_objects(RDFS.subClassOf)):
            for obj in list(self.graph.subjects(RDF.type, cls)):
                self.graph.add((obj, RDF.type, parent))
        self.paths = list(self.query("link"))

    def add_row(self, row):
        key = self.base[row["id"]]
        mapping = self.fields
        self.graph.add((key, RDF.type, F[mapping["sources"][row["source"]]]))
        for field, value in row.items():
            if field == "builds":
                continue  # The nested table stays in the source mapping.
            predicate = mapping["links"].get(field)
            term = self.base[value] if predicate else Literal(value)
            self.graph.add((key, F[predicate or field], term))
        if row["source"] == "work":
            ticket, issue = ("Ticket", row["id"]), ("Defect", row["issue"])
            pair = (issue, ticket) if row.get("subject") == "issue" else (ticket, issue)
            edge = direction(mapping, row["relation"], *pair)
            if edge:
                self.graph.add((self.base[edge[0]], F.tracks, self.base[edge[1]]))
                self.graph.add((self.base[edge[1]], RDF.type, F.Defect))

    def query(self, name, **bindings):
        text = (ROOT / "queries" / (name + ".rq")).read_text(encoding="utf-8")
        for row in self.graph.query(text, initBindings={k: self.base[v] for k, v in bindings.items()}):
            yield {k: (str(v).removeprefix(str(self.base)) if isinstance(v, URIRef)
                       else v.toPython()) for k, v in row.asdict().items()}

    def select(self, source, **filters):
        return [r for r in self.rows.values() if r["source"] == source
                and all(r.get(k) == v for k, v in filters.items())]

    def check(self):
        valid, report, _ = validate(
            self.graph, shacl_graph=Graph().parse(ROOT / "checks/shape.ttl"), inference="none"
        )
        def local_name(node):
            return str(node).split("/")[-1]
        errors = sorted([
            [local_name(report.value(r, SH.focusNode)), local_name(report.value(r, SH.resultPath))]
            for r in report.objects(None, SH.result)
        ])
        return {"targets": sorted(local_name(t) for cls in (F.Finding, F.Retest)
                                  for t in self.graph.subjects(RDF.type, cls)),
                "conforms": bool(valid), "violations": errors}

    def inferred_targets(self):
        """Contrast RDFS preprocessing with no preprocessing on a separate one-row copy."""
        result = {}
        for step in ("none", "rdfs"):
            one = Graph()
            one.add((F.checkedByResearch, RDFS.domain, F.Finding))
            one.add((self.base.R2, F.checkedByResearch, self.base.team))
            one.add((self.base.R2, F.uses, self.base.E2))
            one.add((self.base.E2, RDF.type, F.Evidence))
            valid, report, _ = validate(
                one, shacl_graph=Graph().parse(ROOT / "checks/shape.ttl"),
                inference=step, inplace=True
            )
            result[step] = {"R2_selected": (self.base.R2, RDF.type, F.Finding) in one,
                            "conforms": bool(valid),
                            "paths": sorted(str(path).split("/")[-1] for path in
                                            report.objects(None, SH.resultPath))}
        return result

    def mapping(self, project):
        return only(self.select("mapping", project=project))

    def service(self, row):
        return only([s for s in self.select("service", account=row["account"],
                                          environment=row["environment"], project=row["project"])
                     if self.as_of < moment(s["until"])])

    def conclusion(self, key):
        """Find a supported claim. Every returned ID refers to a record in this batch."""
        feedback = self.rows[key]
        service = self.service(feedback)
        refs = [key]

        def finish(status):
            return {"status": status, "proof": list(dict.fromkeys(refs)),
                    "policy": self.version, "batch": self.batch}

        if not service:
            return finish("manual")
        refs.append(service["id"])
        findings = self.select("cause", ref=key, project=feedback["project"])
        if not findings:
            return finish("recorded")
        finding = only(findings)
        if not finding:
            return finish("manual")
        evidence = only(self.select("material", ref=key, id=finding.get("evidence")))
        if (not evidence or not evidence.get("evidenceRevision")
                or evidence["evidenceRevision"] != finding.get("evidenceRevision")):
            return finish("manual")
        refs.extend((evidence["id"], finding["id"]))
        if finding["result"] == "configuration":
            return finish("configuration")
        if finding["result"] != "defect" or not finding.get("issue"):
            return finish("manual")
        match = [path for path in self.paths if path["feedback"] == key]
        if not match:
            return finish("confirmed")
        path = only(match)
        if path is None:
            return finish("manual")
        if not path.get("receipt"):
            return finish("confirmed")
        refs.extend([path["ticket"], path["receipt"]])
        release = only(self.select("release", project=path["project"], issue=path["issue"]))
        if not release:
            return finish("tracked")
        mapping = self.mapping(path["project"])
        if (not mapping or mapping["product"] != release["product"]
                or mapping["builds"].get(release["version"]) != release["build"]):
            return finish("manual")
        refs.extend([mapping["id"], release["id"]])
        # The deployment ledger must certify that the current row was supplied.
        current = self.select("install", environment=feedback["environment"],
                              product=release["product"], result="ok")
        if not current:
            return finish("deployment_unknown")
        newest = max(row["at"] for row in current)
        install = only([r for r in current if r["at"] == newest])
        observations = self.select("inventory", environment=feedback["environment"],
                                   product=release["product"])
        newest_check = max((r["at"] for r in observations), default=None)
        check = only([r for r in observations if r["at"] == newest_check])
        if (not install or not check or check.get("active") != install["id"]
                or check["at"] < install["at"]):
            return finish("deployment_unknown")
        refs.extend([install["id"], check["id"]])
        if install["build"] != release["build"]:
            return finish("older" if install["build"] == mapping["builds"].get("V2") else "manual")
        if install["at"] < release["at"]:
            return finish("manual")
        retests = list(self.query("retest", feedback=key, installation=install["id"],
                                  finding=finding["id"], evidence=evidence["id"]))
        allowed = self.fields["definitions"][self.version]["signers"]
        tests = [r for r in retests if r["who"] in allowed]
        if not tests:
            return finish("installed")
        if len(tests) > 1 and tests[0]["when"] == tests[1]["when"]:
            return finish("manual")
        refs.append(tests[0]["proof"])
        return finish({"pass": "verified", "fail": "retest_failed"}.get(tests[0]["outcome"], "manual"))

    def support(self, role, key):
        """One desk role sees only a permitted case. Notes are never copied to the answer."""
        row = self.rows.get(key)
        if (not row or row["source"] != "desk" or not role.startswith("support")
                or self.roles.get(role) != row["account"] or self.service(row) is None):
            return {"status": "out_of_scope", "proof": []}
        return self.conclusion(key)

    def follow(self, role="engineer"):
        if role != "engineer":
            raise PermissionError("Project access required")
        for desk in self.select("desk", project=self.roles[role]):
            status = self.conclusion(desk["id"])["status"]
            self.graph.set((self.base[desk["id"]], F.progress, Literal(status)))
        return [row["environment"] for row in self.query("follow", project=self.roles[role])]

    def manual_queue(self, role="engineer"):
        """Internal handoff, separate from the environment list and the customer draft."""
        if role != "engineer":
            raise PermissionError("Project access required")
        events = {}
        for row in self.select("desk", project=self.roles[role]):
            status = self.conclusion(row["id"])["status"]
            if status in ("manual", "recorded", "configuration"):
                events[row["id"]] = {"recorded": "triage", "configuration": "configuration",
                                     "manual": "verify"}[status]
        return events
