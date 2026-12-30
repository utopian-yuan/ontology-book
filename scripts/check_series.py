"""Check each distributed PDF against the generated site and the actual manuscript."""
from collections import Counter
from hashlib import sha256
import json
import re
from urllib.parse import unquote, urlsplit

from bs4 import BeautifulSoup
import pymupdf as fitz

from build_lab import NAME, RELEASE
from series import BOOK, ROOT, SITE, source_digest, volumes

WEB = ROOT / "site"
INDEX = ROOT / "books/series.json"
KIT = json.loads((BOOK / "manifest.json").read_text(encoding="utf-8"))["online_revision"] + ".zip"


def norm(text):
    return re.sub(r"\s+", "", text)


def require(ok, issue):
    if not ok:
        raise ValueError(issue)


def web_link(url):
    target = urlsplit(url[len(SITE):])
    path = (WEB / unquote(target.path)).resolve()
    if path.is_dir():
        path /= "index.html"
    require(path.is_relative_to(WEB) and path.is_file(), url)
    if target.fragment:
        require(f'id="{unquote(target.fragment)}"' in path.read_text(encoding="utf-8"), url)


def verify_volume(vol, other, record):
    n = vol["volume"]
    require(vol["pdf"] == record["file"], f"Wrong filename for {n}")
    require(source_digest(vol) == record["source_sha256"], f"Stale PDF for volume {n}, rebuild the pair")
    for asset, field in [(vol["pdf"], "sha256"), (vol["cover"], "cover_sha256")]:
        file = ROOT / asset
        require(sha256(file.read_bytes()).hexdigest() == record[field], asset)
        require(file.read_bytes() == (WEB / asset).read_bytes(), f"Reading site differs for {file}")
    doc = fitz.open(ROOT / vol["pdf"])
    require(doc.metadata["author"] == vol["author"] and vol["label"] in doc.metadata["title"]
            and doc.metadata["subject"] == vol["subtitle"], "Check PDF metadata")
    toc = doc.get_toc()
    starts = record["starts"]
    require(len(doc) == record["pages"] and len(toc) == record["bookmarks"], "Page/bookmark count")
    require([(norm(t), p) for k, t, p in toc if k == 1][2:] ==
            [(norm(title), st) for (_, title, _), st in zip(vol["chapters"], starts, strict=True)],
            f"Chapter bookmarks differ for {n}")
    sections = {norm(t) for _, t, _ in toc}
    pages, local_links, urls, rows = [], 0, set(), []
    for number, page in enumerate(doc, 1):
        blocks = [b for b in page.get_text("blocks") if b[6] == 0]
        body = [b for b in blocks if b[1] < page.rect.height - 40]
        text = "".join(b[4] for b in body)
        pages.append(text)
        require(text.strip() and "\ufffd" not in text, f"Empty page or missing text {n}/{number}")
        if number > 1:
            require("".join(b[4].strip() for b in blocks if b not in body) == str(number),
                    f"Page number {n}/{number}")
            require(all(b[0] >= 32 and b[2] <= page.rect.width - 32 and b[1] >= 29
                        and b[3] <= page.rect.height - 39 for b in body), f"Margins {n}/{number}")
        for link in page.get_links():
            if "uri" in link:
                url = link["uri"]
                require(url.startswith(("https://", "http://", "mailto:")), f"Non-public link {url}")
                urls.add(url)
            else:
                dest = link.get("page", -1)
                require(0 <= dest < len(doc), f"Broken internal link {n}/{number}")
                local_links += 1
                if 3 <= number < starts[0]:
                    rows.append(dest + 1)
    require(rows == starts, f"Clickable contents for {n}")
    require(all(norm(vol[key]) in norm(pages[0]) for key in ["name", "volume", "title", "label", "subtitle", "by"])
            and "广州启明致远" in pages[0], f"Cover of {n}")
    for url in urls:
        if url.startswith(SITE):
            web_link(url)
    required = {SITE + asset for asset in [other["pdf"], other["contents"], KIT, "examples/lab/README.html"]}
    require(required <= {unquote(url) for url in urls}, "Cross-volume or lab links missing")
    counts = Counter()
    for (source, _, _), start, end in zip(vol["chapters"], starts, starts[1:] + [len(doc)+1], strict=True):
        current = norm("".join(pages[start-1:end-1]))
        path = WEB / source.relative_to(ROOT).with_suffix(".html")
        html = BeautifulSoup(path.read_text(encoding="utf-8"), "html.parser")
        link = html.select_one(".sidebar a[download]")["href"]
        require((path.parent / unquote(link)).resolve() == WEB / vol["pdf"], f"First download on {source}")
        for tag in html.article.select("h2, h3, p, li, th, td, pre"):
            value = norm(tag.get_text())
            # The print edition replaces the web-only byline and previous/next controls.
            if n == "02" and tag.name == "p" and tag.select_one('a[href="README.html"]') and (
                    value.startswith("《本体驱动智能》·马金龙编著") or "←" in value or "→" in value):
                continue
            require(value in current, f"PDF text differs from {source.name} ({tag.name}) {value[:65]}")
            if tag.name == "h2":
                require(value in sections, f"Missing section bookmark {source.name}: {value}")
            counts[tag.name] += 1
        counts["table"] += len(html.article.select("table"))
        images = html.article.select("img")
        for i, image in enumerate(images):
            require(all(int(image.get(dim, 0)) > 0 for dim in ("width", "height")), f"Image size: {source}")
            require(image.get("loading") == ("lazy" if i else "eager"), f"Image loading: {source}")
        if n == "02" and source.stem.isdigit():
            require(len(html.article.select("a.case-link")) == 1, f"Missing exercise: {source}")
        counts["img"] += len(images)
    figures, tables, examples = (120, 296, 132) if n == "01" else (80, 132, 45)
    require((counts["img"], counts["table"], counts["pre"]) == (figures, tables, examples),
            f"Check images, tables or code samples {counts}")
    for name, count in [("图", figures), ("表", tables)]:
        numbers = set(re.findall(r"^" + name + r" *([A-F0-9]+-\d+)[ 　]", "\n".join(pages), re.M))
        require(len(numbers) == count, f"Check {name} in {n}: {len(numbers)}")
    print(f"{n}: {len(doc)} pages, {len(toc)} bookmarks, {local_links} local links, {dict(counts)}")


def check_v216():
    """Validate the public reading copy independently of the frozen first edition."""
    folder = BOOK / "practice/v216"
    record = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
    pdf = ROOT / record["pdf"]
    for path in (pdf, WEB / record["pdf"]):
        require(sha256(path.read_bytes()).hexdigest() == record["sha256"], f"V2.16 checksum: {path}")
    with fitz.open(pdf) as doc:
        require(len(doc) == record["pages"] == 360 and len(doc.get_toc()) == 213, "V2.16 pages/bookmarks")
        require(doc.metadata["author"].split() == record["authors"], "V2.16 byline")
        require(not doc[1].get_image_info() and "马金龙" in doc[1].get_text(), "Use a typed preface credit")
        require(not doc.embfile_names(), "Unexpected embedded files")
        destinations = []
        for i, page in enumerate(doc):
            require(page.get_text().strip(), f"Empty V2.16 page {i + 1}")
            for link in page.get_links():
                if link["kind"] == fitz.LINK_GOTO:
                    destinations.append(link["page"])
                else:
                    require(link.get("uri", "").startswith(("https://", "http://")), "Unexpected PDF link")
        require(len(destinations) == 198 and all(0 <= i < len(doc) for i in destinations), "V2.16 contents")

    keys = [f"{i:02}" for i in range(15)] + ["A", "B", "C", "references", "thanks"]
    require([item["path"] for item in record["items"]] == [key + ".md" for key in keys], "V2.16 order")
    counts = Counter()
    for key in keys:
        article = BeautifulSoup((WEB / "book/practice/v216" / (key + ".html")).read_text(
            encoding="utf-8"), "html.parser").article
        for tag in ("table", "tr", "img", "pre"):
            counts[tag] += len(article.select(tag))
        if key.isdigit() and key != "00":
            require(article.select_one(f'a[href="../{key}.html#focus-{key}"]'), f"Lost exercise {key}")
        for i, image in enumerate(article.select("img")):
            require(image.get("loading") == ("lazy" if i else "eager"), f"V2.16 figure loading {key}")
            require(image.find_parent(class_="chapter-display"), f"V2.16 figure caption {key}")
    require(counts == Counter(table=132, tr=892, img=80, pre=45), f"V2.16 rendered counts {counts}")
    print(f"V2.16: 360 pages, 198 destinations, 20 sections, {dict(counts)}")


def main():
    check_v216()
    pair = volumes()
    records = json.loads(INDEX.read_text(encoding="utf-8"))
    require(KIT == RELEASE["pdf_lab"] + ".zip" and RELEASE["pdf_lab"] in RELEASE["labs"], "Check the printed lab edition")
    require(all(vol["edition"] == RELEASE["series"] for vol in pair), "Series edition mismatch")
    for entry, record in zip(RELEASE["volumes"], records, strict=True):
        require(entry["path"] == record["file"] and entry["sha256"] == record["sha256"], "Volume digest")
    for revision, digest in RELEASE["labs"].items():
        require(sha256((WEB / (revision + ".zip")).read_bytes()).hexdigest() == digest, revision)
    for i, (vol, record) in enumerate(zip(pair, records, strict=True)):
        verify_volume(vol, pair[1-i], record)
    for page in ("index.html", "README.en.html"):
        parsed = BeautifulSoup((WEB / page).read_text(encoding="utf-8"), "html.parser")
        downloads = [unquote(a["href"]) for a in parsed.select(".bookshelf a[download], .shared-lab a[download]")]
        require(downloads == [pair[0]["pdf"], "books/02-enterprise-v2.16.pdf", NAME], f"Download order in {page}")


if __name__ == "__main__":
    main()
