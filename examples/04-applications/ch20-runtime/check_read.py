"""Compare an empty ticket result with three failed reads of the local demo."""
import argparse
import json
import tempfile
from contextlib import closing
from pathlib import Path

from rdflib import Graph, RDF

from case_store import B, connect, setup
from replay import session


def read(path: Path, case: str) -> dict:
    setup(path)
    with closing(connect(path)) as db, db:
        if case == "denied":
            db.execute("DELETE FROM grants WHERE actor='li' AND project='P' AND op='read_case'")
        if case == "untyped":
            graph = Graph().parse(data=db.execute("SELECT snapshot FROM data").fetchone()[0],
                                  format="turtle")
            graph.remove((B.D4, RDF.type, B.Defect))
            db.execute("UPDATE data SET snapshot=?", (graph.serialize(format="turtle"),))
    with session(path) as client:
        client.discover()
        args = {} if case == "missing_parameter" else {"feedback": "F17"}
        envelope = client.exchange("tools/call", {"name": "read_case", "arguments": args})
    if "error" in envelope:
        return {"error.code": envelope["error"]["code"]}
    result = envelope["result"]
    fields = json.loads(result["content"][0]["text"])
    if result["isError"]:
        return {"result.isError": True, "reason": fields["reason"]}
    return {"result.isError": False, "feedback": fields["feedback"],
            "confirmed": fields["confirmed"], "ticket": fields["ticket"]}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--check", action="store_true")
    options = cli.parse_args()
    expected = {
        "normal": {"result.isError": False, "feedback": "F17", "confirmed": True, "ticket": None},
        "missing_parameter": {"error.code": -32602},
        "denied": {"result.isError": True, "reason": "PERMISSION_DENIED"},
        "untyped": {"result.isError": True, "reason": "TYPE_MISMATCH"},
    }
    with tempfile.TemporaryDirectory(prefix="book-read-") as directory:
        observed = {case: read(Path(directory) / f"{case}.db", case) for case in expected}
    if options.check and observed != expected:
        raise SystemExit(f"Read exercise changed: {observed}")
    print(json.dumps(observed, ensure_ascii=False, indent=2))
