"""Replay section 17.3 with SQLite, fixed inputs and a prescribed order.

The two snapshots are explicit tables of keys. This checks answers to the
teaching examples, not transaction isolation or performance under load.
"""
import argparse
import json
import sqlite3
from contextlib import closing


def replay(db: sqlite3.Connection) -> dict:
    db.execute("CREATE TABLE entries (snapshot TEXT, k INTEGER, PRIMARY KEY(snapshot,k))")
    for name, keys in (("S1", (10, 20, 30, 40)), ("S2", (10, 15, 20, 40))):
        db.executemany("INSERT INTO entries VALUES (?,?)", [(name, key) for key in keys])

    def page(snapshot: str, offset: int = 0, after: int = 0) -> list[int]:
        rows = db.execute(
            "SELECT k FROM entries WHERE snapshot=? AND k>? ORDER BY k LIMIT 2 OFFSET ?",
            (snapshot, after, offset),
        )
        return [row[0] for row in rows]

    first = page("S1")
    result = {
        "offset_new": first + page("S2", offset=2),
        "cursor_new": first + page("S2", after=first[-1]),
        "cursor_original": first + page("S1", after=first[-1]),
    }

    db.execute("CREATE TABLE manuscript (id TEXT PRIMARY KEY, rev INTEGER NOT NULL, editor TEXT)")
    db.execute("INSERT INTO manuscript VALUES ('M1',7,NULL)")
    db.commit()
    changes = []
    for editor in ("林", "周"):
        with db:
            update = db.execute(
                "UPDATE manuscript SET editor=?, rev=rev+1 WHERE id=? AND rev=?",
                (editor, "M1", 7),
            )
        current = db.execute("SELECT rev,editor FROM manuscript WHERE id='M1'").fetchone()
        changes.append([editor, update.rowcount, *current])
    result["writes"] = changes
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    with closing(sqlite3.connect(":memory:")) as connection:
        actual = replay(connection)
    print(json.dumps(actual, indent=2, ensure_ascii=False))
    if args.check and actual != {
        "offset_new": [10, 20, 20, 40],
        "cursor_new": [10, 20, 40],
        "cursor_original": [10, 20, 30, 40],
        "writes": [["林", 1, 8, "林"], ["周", 0, 8, "林"]],
    }:
        raise SystemExit("Unexpected pagination or version-guard result")
