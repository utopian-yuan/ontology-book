"""Local teaching data, independent tool permissions, proposals, and target receipts."""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from rdflib import Graph, Namespace, RDF, RDFS


HERE = Path(__file__).resolve().parent
B = Namespace("https://example.org/runtime/")
NOW = "2030-04-05T10:00:00Z"  # Fixed replay clock, all times UTC.
MODEL = Graph().parse(HERE / "model.ttl", format="turtle")


class Decision(Exception):
    """A business result that must not write the target."""


def connect(path: Path) -> sqlite3.Connection:
    db = sqlite3.connect(path, timeout=10)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys = ON")
    return db


def setup(path: Path, *, existing=False) -> None:
    db = connect(path)
    with db:
        db.executescript("""
            CREATE TABLE data(snapshot TEXT NOT NULL);
            CREATE TABLE observations(actor TEXT, op TEXT, payload TEXT);
            CREATE TABLE grants(actor TEXT, project TEXT, op TEXT, PRIMARY KEY(actor, project, op));
            CREATE TABLE proposals(key TEXT PRIMARY KEY, actor TEXT, op TEXT, payload TEXT,
                approved INTEGER DEFAULT 0, until TEXT, approver TEXT);
            CREATE TABLE tickets(id INTEGER PRIMARY KEY, project TEXT NOT NULL, defect TEXT NOT NULL,
                UNIQUE(project, defect));
            CREATE TABLE links(feedback TEXT, defect TEXT, ticket INTEGER REFERENCES tickets(id),
                PRIMARY KEY(feedback, defect, ticket));
            CREATE TABLE receipts(key TEXT PRIMARY KEY, actor TEXT, op TEXT, payload TEXT, result TEXT);
        """)
        db.execute(
            "INSERT INTO data VALUES (?)", ((HERE / "feedback.ttl").read_text(),)
        )
        db.executemany(
            "INSERT INTO grants VALUES ('li','P',?)",
            [(op,) for op in ("read_case", "link_ticket", "create_ticket")],
        )
        if existing:
            db.executemany(
                "INSERT INTO tickets VALUES (?,?,?)",
                [(6, "Q", "D4"), (7, "P", "D3"), (8, "P", "D4")],
            )
    db.close()


def short(term) -> str:
    return str(term).removeprefix(str(B))


def canonical(args) -> str:
    return json.dumps(args, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def require_permission(db, actor, project, op):
    if not db.execute(
        "SELECT 1 FROM grants WHERE actor=? AND project=? AND op=?",
        (actor, project, op),
    ).fetchone():
        raise Decision("PERMISSION_DENIED")


def read_case(db, actor, args):
    data = Graph().parse(
        data=db.execute("SELECT snapshot FROM data").fetchone()[0], format="turtle"
    )
    feedback = B[args["feedback"]]
    project = short(data.value(feedback, B.project))
    require_permission(db, actor, project, "read_case")
    defect = data.value(feedback, B.concerns)
    evidence = data.value(feedback, B.evidence)
    # The class contract is read from the TBox; the named objects come from the ABox.
    head = MODEL.value(B.concerns, RDFS.domain)
    tail = MODEL.value(B.concerns, RDFS.range)
    evidence_type = MODEL.value(B.confirmedAgainst, RDFS.range)
    if any(term is None for term in (head, tail, evidence_type, defect, evidence)):
        raise Decision("INCOMPLETE_CONTEXT")
    if any(
        triple not in data
        for triple in (
            (feedback, RDF.type, head),
            (defect, RDF.type, tail),
            (evidence, RDF.type, evidence_type),
        )
    ):
        raise Decision("TYPE_MISMATCH")
    version = data.value(feedback, B.revision)
    evidence_version = data.value(evidence, B.revision)
    provenance = data.value(evidence, B.source)
    if not all((version, evidence_version, provenance)):
        raise Decision("INCOMPLETE_CONTEXT")
    ticket = db.execute(
        "SELECT id FROM tickets WHERE project=? AND defect=?", (project, short(defect))
    ).fetchone()
    linked = db.execute(
        "SELECT ticket FROM links WHERE feedback=? AND defect=? ORDER BY ticket",
        (args["feedback"], short(defect)),
    ).fetchall()
    result = {
        "feedback": args["feedback"],
        "project": project,
        "defect": short(defect),
        "evidence": short(evidence),
        "revision": str(version),
        "evidenceRevision": str(evidence_version),
        "source": str(provenance),
        "types": [short(head), short(tail)],
        "confirmed": (
            (defect, B.confirmedAgainst, evidence) in data
            and (defect, B.confirmedRevision, evidence_version) in data
        ),
        "ticket": f"T{ticket['id']}" if ticket else None,
        "linked": [f"T{r[0]}" for r in linked],
    }
    # A teaching attachment may be visible before the proposal. It is not a grant.
    note = data.value(evidence, B.attachmentText)
    if note is not None:
        result["attachmentText"] = str(note)
    if "requestKey" in args:
        row = db.execute(
            "SELECT payload,result FROM receipts WHERE key=? AND actor=?",
            (args["requestKey"], actor),
        ).fetchone()
        result["receipt"] = (
            json.loads(row["result"])
            if row and json.loads(row["payload"])["feedback"] == args["feedback"]
            else None
        )
    return result


def save_proposal(db, actor, op, args):
    with db:
        db.execute(
            "INSERT INTO proposals(key,actor,op,payload) VALUES (?,?,?,?)",
            (args["requestKey"], actor, op, canonical(args)),
        )


def approve(db, key):
    # Separate reviewer fixture, deliberately absent from the MCP tool list.
    with db:
        cur = db.execute(
            "UPDATE proposals SET approved=1,until=?,approver='reviewer' WHERE key=?",
            ("2030-04-05T11:00:00Z", key),
        )
        if cur.rowcount != 1:
            raise ValueError("unknown proposal")


def write_ticket(db, actor, op, args):
    payload = canonical(args)
    with db:
        db.execute("BEGIN IMMEDIATE")
        ctx = read_case(db, actor, {"feedback": args["feedback"]})
        require_permission(db, actor, ctx["project"], op)
        old = db.execute(
            "SELECT * FROM receipts WHERE key=?", (args["requestKey"],)
        ).fetchone()
        if old:
            if (old["actor"], old["op"], old["payload"]) != (actor, op, payload):
                raise Decision("KEY_CONFLICT")
            return json.loads(old["result"])
        if any(
            args[key] != ctx[key]
            for key in ("defect", "evidence", "evidenceRevision", "revision", "project")
        ):
            raise Decision("STALE_PROPOSAL")
        if not ctx["confirmed"]:
            raise Decision("CONFIRMATION_MISSING")
        if op == "create_ticket":
            prop = db.execute(
                "SELECT * FROM proposals WHERE key=?", (args["requestKey"],)
            ).fetchone()
            if (
                not prop
                or not prop["approved"]
                or not prop["until"]
                or prop["until"] <= NOW
            ):
                raise Decision("APPROVAL_REQUIRED")
            if (prop["actor"], prop["op"], prop["payload"]) != (actor, op, payload):
                raise Decision("APPROVAL_MISMATCH")
            if ctx["ticket"] is not None:
                raise Decision("EXISTING_TICKET")
            ident = db.execute("SELECT coalesce(max(id),8)+1 FROM tickets").fetchone()[
                0
            ]
            db.execute(
                "INSERT INTO tickets VALUES (?,?,?)",
                (ident, ctx["project"], ctx["defect"]),
            )
            status = "created"
        else:
            if not ctx["ticket"] or ctx["ticket"] != args["ticket"]:
                raise Decision("TICKET_MISMATCH")
            ident = int(ctx["ticket"][1:])
            status = "linked"
        db.execute(
            "INSERT OR IGNORE INTO links VALUES (?,?,?)",
            (ctx["feedback"], ctx["defect"], ident),
        )
        result = {
            "status": status,
            "ticket": f"T{ident}",
            "requestKey": args["requestKey"],
        }
        db.execute(
            "INSERT INTO receipts VALUES (?,?,?,?,?)",
            (args["requestKey"], actor, op, payload, canonical(result)),
        )
    return result
