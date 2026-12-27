"""Check the V2.13 companion without access to the private Word source."""
import ast
from collections import Counter
import json
from pathlib import Path
import re
import sqlite3

from rdflib import Graph
from rdflib.plugins.sparql import prepareQuery
import yaml


BOOK = Path(__file__).resolve().parents[1] / "book"
VOLUME = BOOK / "practice"


def check_sql(query):
    with sqlite3.connect(":memory:") as db:
        db.execute("""CREATE TABLE parameter_history (
            object_id, parameter_type, value, unit, evidence_id,
            valid_from, valid_to, recorded_from, recorded_to)""")
        db.execute("""INSERT INTO parameter_history VALUES
            ('P', 'flow', 640, 'm3/h', 'a', 1, NULL, 1, 6),
            ('P', 'flow', 650, 'm3/h', 'b', 3, 10, 6, NULL)""")
        for valid, known, expected in [(4, 5, [640]), (3, 6, [650]), (10, 7, [])]:
            rows = db.execute(query, dict(object_id="P", parameter_type="flow",
                                         valid_at=valid, known_at=known))
            if [row[0] for row in rows] != expected:
                raise ValueError("Review validity and recording time boundaries in chapter 5")


def main():
    book = json.loads((BOOK / "manifest.json").read_text(encoding="utf-8"))
    chapters = {c["number"]: c["path"] for c in book["items"] if c["kind"] == "chapter"}
    volume = json.loads((BOOK / book["companion"]).read_text(encoding="utf-8"))
    entries = volume["chapters"]
    if [c["chapter"] for c in entries] != list(range(1, 15)):
        raise ValueError("Expected practice chapters 1 through 14")
    directory = (VOLUME / "README.md").read_text(encoding="utf-8")
    texts = []
    for item in entries:
        name = item["path"]
        source = (VOLUME / name).read_text(encoding="utf-8")
        target = chapters[item["main_chapter"]]
        original = (BOOK / target).read_text(encoding="utf-8")
        heading = f"# 实践篇 {item['chapter']:02}　{item['title']}"
        if (source.splitlines()[0] != heading or item["question"] not in source
                or f"]({name})" not in directory or f"](../{target})" not in source
                or f"](../practice/{name})" not in original):
            raise ValueError(f"Review heading, opening question and paired links for {name}")
        texts.append(source)
    texts.append((VOLUME / "appendix.md").read_text(encoding="utf-8"))
    body = "\n".join(texts)
    figures = re.findall(r"^!\[图(\d+-\d+) .*?\]\(figures/([\d-]+)\.png\)$", body, re.M)
    numbers = {n for n, _ in figures}
    if (len(figures) != 80 or len(numbers) != 80 or any(a != b for a, b in figures)
            or numbers != {p.stem for p in (VOLUME / "figures").glob("*.png")}):
        raise ValueError("Review the 80 figure numbers and images")
    captions = re.findall(r"^\*\*表([A-C\d]+-\d+) ", body, re.M)
    rows = re.findall(r"^\| .*\|$", body, re.M)
    if len(captions) != 132 or len(set(captions)) != 132 or len(rows) - len(captions) != 892:
        raise ValueError("Review the 132 tables and 892 rows")
    refs = (VOLUME / "references.md").read_text(encoding="utf-8")
    anchors = re.findall(r'id="ref-(\d+)"', refs)
    if list(map(int, anchors)) != list(range(1, 70)) or refs.count("[查看来源](") != 68:
        raise ValueError("Review reference numbers and source links")
    for group, first in re.findall(r"\[〔(.*?)〕\]\(references.md#ref-(\d+)\)", body):
        ids = re.findall(r"\d+", group)
        if ids[0] != first or not set(ids).issubset(anchors):
            raise ValueError(f"Review citation {group}")
    blocks = Counter()
    parsers = {"python": ast.parse, "json": json.loads, "yaml": yaml.safe_load,
               "sparql": prepareQuery, "sql": check_sql,
               "turtle": lambda code: Graph().parse(data=code, format="turtle")}
    for lang, code in re.findall(r"^```(\w+)\n(.*?)\n```$", body, re.M | re.S):
        parsers[lang](code)
        blocks[lang] += 1
    if blocks != Counter(python=21, json=9, yaml=11, turtle=2, sparql=1, sql=1):
        raise ValueError(f"Unexpected code blocks: {blocks}")
    print("V2.13: 14 chapter pairs, 80 figures, 132 tables, 892 rows, 69 references, 45 examples OK")


if __name__ == "__main__":
    main()
