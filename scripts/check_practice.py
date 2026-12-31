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
        heading = f"# 企业进阶篇 第 {item['chapter']} 章　{item['title']}"
        n = f"{item['chapter']:02}"
        opening = f'id="focus-{n}"'
        start, resume = f'id="transfer-{n}"', f'id="continue-{n}"'
        if (source.count(opening) != 1 or original.count(start) != 1 or original.count(resume) != 1
                or original.index(start) >= original.index(resume)):
            raise ValueError(f"Missing or disordered reading stops: {n}")
        for text, anchor, section in ((source, opening, item["companion_section"]),
                                      (original, start, item["main_section"])):
            level = "###?" if section.count(".") > 1 else "##"
            headings = re.findall(r"^" + level + r" ([0-9.]+)　", text.split(anchor)[0], re.M)
            if not headings or headings[-1] != section:
                raise ValueError(f"{n} must land in {section}")
        exercise = source.split(opening, 1)[1].split("回到基础与实战篇第", 1)[0]
        if not re.search(r"对读材料.+\n>\n> [*][*]对读练习", exercise):
            raise ValueError(f"Direct entry lacks a local brief: {n}")
        expected = {"08": ("41", "42", "43"), "10": ("100", "80", "92%"),
                    "11": ("A、B、C、D", "E、F"), "12": ("教合-09", "验-17", "包甲", "包乙"),
                    "13": ("T-118", "T-119", "OP-30", "11:00")}
        if not all(x in exercise.split("对读练习")[0] for x in expected.get(n, ())):
            raise ValueError(f"Incomplete exercise data: {n}")
        if item["lab"]:
            lab = item["lab"]
            lesson = (BOOK.parent / "examples/lab/迁移练习.md").read_text(encoding="utf-8")
            if (any(f"迁移练习.md#{lab}" not in t for t in [original, source])
                    or f'id="{lab}"' not in lesson or f"python lab.py case {lab}" not in lesson):
                raise ValueError(f"Review case {lab}")
        if (source.splitlines()[0] != heading or item["question"] not in source
                or f"]({name})" not in directory or f"](../{target}#transfer-{n})" not in source
                or f"](../{target}#continue-{n})" not in source
                or f"]({name}#focus-{n})" not in directory
                or f"](../practice/{name}#focus-{n})" not in original):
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
    check_samples(body)
    latest = VOLUME / "v216"
    texts = [p.read_text(encoding="utf-8") for p in sorted(latest.glob("*.md")) if p.stem != "README"]
    if len(texts) != 20 or "signature.png" in "".join(texts):
        raise ValueError("Review the V2.16 public reading files")
    refs = (latest / "references.md").read_text(encoding="utf-8")
    if list(map(int, re.findall(r"^\[(\d+)\]", refs, re.M))) != list(range(1, 73)) or refs.count("](http") != 70:
        raise ValueError("Review the V2.16 references")
    check_samples("\n".join(texts))
    print("V2.13: 14 chapter pairs, 80 figures, 132 tables, 892 rows, 69 references, 45 examples OK")
    print("V2.16: 20 units, 72 references, 45 examples OK")


def check_samples(body):
    blocks = Counter()
    parsers = {"python": ast.parse, "json": json.loads, "yaml": yaml.safe_load,
               "sparql": prepareQuery, "sql": check_sql,
               "turtle": lambda code: Graph().parse(data=code, format="turtle")}
    for lang, code in re.findall(r"^```(\w+)\n(.*?)\n```$", body, re.M | re.S):
        parsers[lang](code)
        blocks[lang] += 1
    if blocks != Counter(python=21, json=9, yaml=11, turtle=2, sparql=1, sql=1):
        raise ValueError(f"Unexpected code blocks: {blocks}")



if __name__ == "__main__":
    main()
