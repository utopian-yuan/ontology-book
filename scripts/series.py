"""Edition metadata common to the website, print builder and release checks."""
import json
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = "https://utopian-yuan.github.io/ontology-book/"
BOOK = ROOT / "book"


def volumes():
    books = []
    for base in (BOOK, BOOK / "practice"):
        meta = json.loads((base / "manifest.json").read_text(encoding="utf-8"))
        vol = meta["series"].copy()
        first = vol["volume"] == "01"
        vol["title"], vol["subtitle"] = meta["title"].split("：", 1)
        vol["author"] = "、".join(meta["authors"]) if first else meta["author"]
        vol["by"] = vol["author"] + (" 著" if first else " 编著")
        vol["cover"] = f'images/series-{vol["volume"]}.png'
        vol["contents"] = "book/目录.html" if first else "book/practice/README.html"
        vol["chapters"] = []
        if first:
            vol["parts"] = {p["number"]: p["title"] for p in meta["parts"]}
            for item in meta["items"]:
                vol["chapters"].append((base / item["path"], item["title"], item["part"]))
        else:
            vol["chapters"].append((base / "00-卷首.md", "自序、编者按与前言", 0))
            for c in meta["chapters"]:
                vol["chapters"].append((base / c["path"], f'第 {c["chapter"]} 章　{c["title"]}', 1))
            for file, title in [("appendix", "附录"), ("references", "参考文献"), ("thanks", "致谢")]:
                vol["chapters"].append((base / (file + ".md"), title, 2))
        books.append(vol)
    return books


def source_digest(vol):
    files = {ROOT / "scripts" / name for name in (
        "series.py", "print_series.py", "print.css", "rewrite_links.lua", "requirements-print.txt")}
    files.update(path for path, *_ in vol["chapters"])
    files.update([BOOK / "manifest.json", BOOK / "practice/manifest.json"])
    folder = BOOK / ("assets" if vol["volume"] == "01" else "practice/figures")
    files.update(p for p in folder.rglob("*") if p.suffix.lower() in {".svg", ".png", ".jpg"})
    digest = sha256()
    for path in sorted(files):
        digest.update(path.relative_to(ROOT).as_posix().encode() + b"\0")
        digest.update(sha256(path.read_bytes()).digest())
    return digest.hexdigest()
