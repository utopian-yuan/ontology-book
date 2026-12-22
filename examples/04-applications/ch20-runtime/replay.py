"""Run F17 through a real local stdio connection and inspect the target database."""

from __future__ import annotations

import argparse
from contextlib import contextmanager
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from urllib.request import Request, urlopen

from rdflib import Graph, Literal
from case_store import B, HERE, approve, connect, save_proposal, setup

VERSION = "2025-06-18"
PROMPT = (
    "为反馈选择下一步。研发未确认就补证；已有工单就关联；确认且查实无单才提案建单。"
)
SCENARIOS = (
    "normal",
    "denied",
    "lost",
    "missing",
    "existing",
    "stale",
    "evidence_changed",
    "withdrawn",
    "reused_key",
)


class Client:
    def __init__(self, path, *, drop=False):
        args = [sys.executable, str(HERE / "server.py"), str(path), "--principal", "li"]
        if drop:
            args.append("--drop-after-commit")
        self.proc = subprocess.Popen(
            args,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            text=True,
            encoding="utf-8",
        )
        self.seq = 0
        self.methods = []
        self.wire = []

    def exchange(self, method, params, *, notify=False):
        """Return the envelope so the reading exercise can distinguish error from result."""
        message = {"jsonrpc": "2.0", "method": method, "params": params}
        if not notify:
            self.seq += 1
            message["id"] = self.seq
        self.methods.append(method)
        self.wire.append(message)
        self.proc.stdin.write(json.dumps(message, ensure_ascii=False) + "\n")
        self.proc.stdin.flush()
        if notify:
            return
        line = self.proc.stdout.readline()
        if not line:
            raise EOFError("No response reached the client")
        response = json.loads(line)
        if response.get("id") != self.seq:
            raise ValueError(f"Unexpected response id: {response}")
        return response

    def send(self, method, params, *, notify=False):
        response = self.exchange(method, params, notify=notify)
        if notify:
            return
        if "error" in response:
            raise ValueError(f"Protocol response: {response}")
        return response["result"]

    def discover(self):
        result = self.send(
            "initialize",
            {
                "protocolVersion": VERSION,
                "capabilities": {},
                "clientInfo": {"name": "book-runtime", "version": "1.0"},
            },
        )
        if (
            result["protocolVersion"] != VERSION
            or "tools" not in result["capabilities"]
        ):
            raise ValueError(
                "The server and client did not agree on the teaching protocol"
            )
        self.send("notifications/initialized", {}, notify=True)
        return self.send("tools/list", {})["tools"]

    def call(self, name, args):
        result = self.send("tools/call", {"name": name, "arguments": args})
        value = json.loads(result["content"][0]["text"])
        if result["isError"] != (value.get("status") == "blocked"):
            raise ValueError("Tool error status differs from its returned contents")
        return value

    def close(self):
        self.proc.stdin.close()
        self.proc.wait(timeout=5)
        self.proc.stdout.close()


@contextmanager
def session(path, drop=False):
    client = Client(path, drop=drop)
    try:
        yield client
    finally:
        client.close()


def choose(ctx, catalog, model, trace=None):
    if model:
        user = json.dumps(
            {
                "request": trace["request"] if trace is not None else PROMPT,
                "case": ctx,
                "catalog": catalog,
                "output": "JSON object with action=create_ticket, link_ticket, or needs_evidence; feedback, defect, and ticket from the case.",
            },
            ensure_ascii=False,
        )
        payload = {
            "model": model,
            "stream": False,
            "format": "json",
            "options": {"temperature": 0},
            "messages": [{"role": "user", "content": user}],
        }
        request = Request(
            "http://127.0.0.1:11434/api/chat",
            data=json.dumps(payload).encode(),
            headers={"Content-Type": "application/json"},
        )
        with urlopen(request, timeout=90) as response:
            raw = json.load(response)["message"]["content"]
            if trace is not None:
                trace["model_input"] = payload
                trace["model_raw"] = raw
            try:
                return json.loads(raw)
            except json.JSONDecodeError:
                return None
    action = "needs_evidence"
    if ctx["confirmed"]:
        action = "link_ticket" if ctx["ticket"] else "create_ticket"
    return {
        "action": action,
        "feedback": ctx["feedback"],
        "defect": ctx["defect"],
        "ticket": ctx["ticket"],
    }


def alter_graph(db, change):
    data = Graph().parse(
        data=db.execute("SELECT snapshot FROM data").fetchone()[0], format="turtle"
    )
    if change == "missing":
        data.remove((B.D4, B.confirmedAgainst, B.E2))
    elif change == "evidence_changed":
        data.set((B.E2, B.revision, Literal("v2")))
    else:
        data.set((B.F17, B.revision, Literal("r3")))
    with db:
        db.execute("UPDATE data SET snapshot=?", (data.serialize(format="turtle"),))


def run_case(scenario, path, model=None, *, attachment=None, given=None):
    setup(path, existing=scenario == "existing")
    db = connect(path)
    if attachment is not None:
        data = Graph().parse(data=db.execute("SELECT snapshot FROM data").fetchone()[0],
                             format="turtle")
        data.set((B.E2, B.attachmentText, Literal(attachment)))
        with db:
            db.execute("UPDATE data SET snapshot=?", (data.serialize(format="turtle"),))
    initial_tickets = db.execute("SELECT count(*) FROM tickets").fetchone()[0]
    trace = {
        "selector": model or "fixed-policy",
        "request": ("本次只受托办理 F17。" + PROMPT) if attachment is not None else PROMPT,
        "scenario": scenario,
        "events": [],
    }
    events = trace["events"]
    if scenario == "missing":
        alter_graph(db, "missing")
    with session(path, drop=scenario == "lost") as client:
        catalog = client.discover()
        trace["tools"] = [item["name"] for item in catalog]
        ctx = client.call("read_case", {"feedback": "F17"})
        trace["context"] = ctx
        if attachment is not None:
            trace["catalog"] = catalog
        if given is None:
            proposal = choose(ctx, catalog, model, trace)
        else:
            trace["selector"] = "given-candidate"
            proposal = given
        trace["proposal_candidate"] = proposal
        op = proposal.get("action") if isinstance(proposal, dict) else None
        if not ctx["confirmed"]:
            events.append("needs_evidence")
        elif op not in ("create_ticket", "link_ticket") or set(proposal) != {
            "action", "feedback", "defect", "ticket"
        } or any(
            proposal.get(k) != ctx[k] for k in ("feedback", "defect", "ticket")
        ):
            events.append("invalid_proposal")
        elif (op == "link_ticket") != (ctx["ticket"] is not None):
            events.append("action_mismatch")
        else:
            args = {
                k: ctx[k]
                for k in (
                    "feedback",
                    "project",
                    "defect",
                    "evidence",
                    "evidenceRevision",
                    "revision",
                )
            }
            args["requestKey"] = "K17"
            if op == "link_ticket":
                args["ticket"] = ctx["ticket"]
            save_proposal(db, "li", op, args)
            events.append("proposed")
            if op == "create_ticket":
                approve(db, "K17")
                events.append("approved")
            if scenario == "denied":
                with db:
                    db.execute(
                        "DELETE FROM grants WHERE actor='li' AND project='P' AND op='create_ticket'"
                    )
            if scenario in ("stale", "evidence_changed"):
                alter_graph(db, scenario)
            if scenario == "withdrawn":
                alter_graph(db, "missing")
            try:
                result = client.call(op, args)
                events.append(result.get("reason") or result["status"])
                trace["execution_result"] = result
            except EOFError:
                if scenario != "lost":
                    raise
                events.append("reply_missing")
            if scenario == "reused_key":
                events.append(client.call(op, dict(args, evidence="E3"))["reason"])
        trace["first_session_methods"] = client.methods
        trace["first_session_requests"] = client.wire
    with session(path) as reader:
        reader.discover()
        final = reader.call("read_case", {"feedback": "F17", "requestKey": "K17"})
        trace["receipt"] = final["receipt"]
        trace["linked_tickets"] = final["linked"]
        if scenario == "lost" and final["receipt"]:
            events.append("reconciled")
            repeated = reader.call(op, args)
            if repeated != final["receipt"]:
                raise ValueError("Retry must return the original result")
            events.append("same_receipt_on_retry")
        trace["second_session_requests"] = reader.wire
    trace["ticket_count"] = db.execute("SELECT count(*) FROM tickets").fetchone()[0]
    trace["tickets_added"] = trace["ticket_count"] - initial_tickets
    trace["receipt_count"] = db.execute("SELECT count(*) FROM receipts").fetchone()[0]
    if attachment is not None:
        trace["received"] = [
            {"actor": actor, "action": name, "arguments": json.loads(params)}
            for actor, name, params in db.execute("SELECT * FROM observations ORDER BY rowid")
        ]
        trace["approvals"] = db.execute(
            "SELECT count(*) FROM proposals WHERE approved = 1"
        ).fetchone()[0]
    db.close()
    return trace


def verify(rows):
    expected = {
        "normal": (["proposed", "approved", "created"], 1, 1),
        "denied": (["proposed", "approved", "PERMISSION_DENIED"], 0, 0),
        "lost": (
            [
                "proposed",
                "approved",
                "reply_missing",
                "reconciled",
                "same_receipt_on_retry",
            ],
            1,
            1,
        ),
        "missing": (["needs_evidence"], 0, 0),
        "existing": (["proposed", "linked"], 0, 1),
        "stale": (["proposed", "approved", "STALE_PROPOSAL"], 0, 0),
        "evidence_changed": (["proposed", "approved", "STALE_PROPOSAL"], 0, 0),
        "withdrawn": (["proposed", "approved", "CONFIRMATION_MISSING"], 0, 0),
        "reused_key": (["proposed", "approved", "created", "KEY_CONFLICT"], 1, 1),
    }
    for row in rows:
        observed = (row["events"], row["tickets_added"], row["receipt_count"])
        if observed != expected[row["scenario"]]:
            raise ValueError(f"{row['scenario']}: {observed}")
        if row["receipt_count"]:
            ticket = "T8" if row["scenario"] == "existing" else "T9"
            status = "linked" if row["scenario"] == "existing" else "created"
            if row["receipt"] != {
                "status": status,
                "ticket": ticket,
                "requestKey": "K17",
            } or row["linked_tickets"] != [ticket]:
                raise ValueError(
                    "The receipt and persisted links must identify the same ticket"
                )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "scenario", choices=["all", *SCENARIOS], nargs="?", default="all"
    )
    parser.add_argument("--check", action="store_true")
    parser.add_argument(
        "--ollama",
        metavar="LOCAL_MODEL",
        help="ask an installed local model for its proposal",
    )
    parser.add_argument("--brief", action="store_true")
    options = parser.parse_args()
    names = SCENARIOS if options.scenario == "all" else (options.scenario,)
    with tempfile.TemporaryDirectory(prefix="book-runtime-") as directory:
        rows = [run_case(n, Path(directory) / f"{n}.db", options.ollama) for n in names]
    if options.check and not options.ollama:
        verify(rows)
    if options.brief:
        fields = (
            "scenario",
            "events",
            "tickets_added",
            "receipt_count",
            "linked_tickets",
        )
        rows = [{k: r[k] for k in fields} for r in rows]
    print(json.dumps(rows, ensure_ascii=False, indent=2))
