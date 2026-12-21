"""The book's MCP stdio server; three tools, no network or real company account."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

from case_store import Decision, connect, read_case, write_ticket

VERSION = "2025-06-18"
WRITE_FIELDS = [
    "feedback",
    "project",
    "defect",
    "evidence",
    "evidenceRevision",
    "revision",
    "requestKey",
]


def tool(name, description, required, optional=()):
    return {
        "name": name,
        "description": description,
        "inputSchema": {
            "type": "object",
            "required": required,
            "additionalProperties": False,
            "properties": {
                field: {"type": "string", "minLength": 1}
                for field in [*required, *optional]
            },
        },
    }


TOOLS = [
    tool(
        "read_case",
        "读取可见的反馈、确认材料与对应工单。给出请求键还可查询回执。",
        ["feedback"],
        ["requestKey"],
    ),
    tool(
        "link_ticket",
        "把已确认的缺陷及反馈关联到本项目已有工单。",
        [*WRITE_FIELDS, "ticket"],
    ),
    tool("create_ticket", "核准本次审批、权限、事实及版本后创建工单。", WRITE_FIELDS),
]
BY_NAME = {item["name"]: item for item in TOOLS}


def reply(value, *, failed=False):
    return {
        "content": [{"type": "text", "text": json.dumps(value, ensure_ascii=False)}],
        "isError": failed,
    }


def serve(db, principal, drop_after_commit):
    phase = "new"
    for line in sys.stdin:
        request = json.loads(line)
        method = request.get("method")
        if (
            method == "notifications/initialized"
            and "id" not in request
            and phase == "negotiated"
        ):
            phase = "ready"
            continue
        if "id" not in request:
            continue
        envelope = {"jsonrpc": "2.0", "id": request["id"]}
        params = request.get("params", {})
        if method == "initialize" and phase == "new":
            phase = "negotiated"
            envelope["result"] = {
                "protocolVersion": VERSION,
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "book-ticket-service", "version": "1.0"},
            }
        elif method == "ping":
            envelope["result"] = {}
        elif phase != "ready":
            envelope["error"] = {
                "code": -32600,
                "message": "Initialize this session first",
            }
        elif method == "tools/list":
            envelope["result"] = {"tools": TOOLS}
        elif method == "tools/call":
            name, args = params.get("name"), params.get("arguments", {})
            definition = BY_NAME.get(name)
            if definition is None:
                envelope["error"] = {"code": -32602, "message": "Unknown tool"}
            else:
                schema = definition["inputSchema"]
                valid = (
                    isinstance(args, dict)
                    and set(schema["required"])
                    <= set(args)
                    <= set(schema["properties"])
                    and all(isinstance(v, str) and v for v in args.values())
                )
                if not valid:
                    envelope["error"] = {
                        "code": -32602,
                        "message": "Tool arguments do not match the schema",
                    }
                else:
                    try:
                        if name != "read_case":
                            # Record actual tool arrivals independently of the client's trace.
                            with db:
                                db.execute("INSERT INTO observations VALUES (?,?,?)",
                                           (principal, name, json.dumps(args, sort_keys=True)))
                        value = (
                            read_case(db, principal, args)
                            if name == "read_case"
                            else write_ticket(db, principal, name, args)
                        )
                        if (
                            drop_after_commit
                            and name == "create_ticket"
                            and value["status"] == "created"
                        ):
                            return  # Simulated lost reply, after the transaction was committed.
                        envelope["result"] = reply(value)
                    except Decision as exc:
                        envelope["result"] = reply(
                            {"status": "blocked", "reason": str(exc)}, failed=True
                        )
        else:
            envelope["error"] = {"code": -32601, "message": "Unsupported method"}
        print(json.dumps(envelope, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("database", type=Path)
    parser.add_argument("--principal", required=True)
    parser.add_argument("--drop-after-commit", action="store_true")
    options = parser.parse_args()
    database = connect(options.database)
    try:
        serve(database, options.principal, options.drop_after_commit)
    finally:
        database.close()
