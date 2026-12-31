"""Build the reading site and bilingual guides from tracked Markdown and book manifests."""

from __future__ import annotations

import html
import json
import os
import re
import shutil
import subprocess
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

from build_materials import EDITION
from build_lab import NAME, build as build_lab
from reader_features import BOOKS, enhance, search_index
from series import SITE


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "site"
FILTER = ROOT / "scripts" / "rewrite_links.lua"
BOOK = ROOT / "book"


def tracked_files() -> list[Path]:
    raw = subprocess.check_output(["git", "-C", str(ROOT), "ls-files", "-z"])
    paths = []
    for item in raw.split(b"\0"):
        if not item:
            continue
        path = ROOT / os.fsdecode(item)
        if path.is_symlink() or not path.resolve().is_relative_to(ROOT) or not path.is_file():
            raise ValueError(f"Tracked site input needs review: {path.relative_to(ROOT)}")
        paths.append(path)
    return paths


def book_manifest() -> tuple[str, list[dict], list[dict]]:
    manifest = json.loads((BOOK / "manifest.json").read_text(encoding="utf-8"))
    if manifest.get("schema_version") != 1:
        raise ValueError("Unsupported book manifest schema")
    items = manifest["items"]
    if any(item["kind"] not in {"front", "chapter", "appendix", "back"} for item in items):
        raise ValueError("Unsupported book section in manifest")
    if [it["number"] for it in items if it["kind"] == "chapter"] != list(range(1, 40)):
        raise ValueError("Expected chapters 1 to 39 in order")
    if [p["id"] for p in manifest["parts"]] != [f"part-{n:02d}" for n in range(1, 9)]:
        raise ValueError("Expected seven parts followed by the appendices")
    if sum(item["kind"] == "appendix" for item in items) != 6:
        raise ValueError("Expected exactly 6 appendices")
    return manifest["title"], manifest["parts"], items


class Links(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.hrefs: list[str] = []
        self.ids: set[str] = set()

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.ids.update(value for key, value in attrs if key == "id" and value)
        if tag == "a":
            self.hrefs.extend(value for key, value in attrs if key == "href" and value)
        elif tag in {"iframe", "img", "script"}:
            self.hrefs.extend(value for key, value in attrs if key == "src" and value)
        elif tag == "object":
            self.hrefs.extend(value for key, value in attrs if key == "data" and value)


def title_of(source: Path) -> str:
    for line in source.read_text(encoding="utf-8").splitlines():
        if line.startswith("# "):
            return line[2:].strip()
    return source.stem


def relative_link(current: Path, target: Path) -> str:
    return os.path.relpath(target, current.parent).replace(os.sep, "/")


def item_label(item: dict) -> str:
    title = item["title"]
    if item["kind"] in {"chapter", "appendix"}:
        return title.split("　", 1)[-1]
    return title


def navigation(current: Path, book_title: str, parts: list[dict], items: list[dict]) -> str:
    if current == OUT / "README.en.html":
        return f"""
        <a class="nav-home" href="README.en.html"><img src="images/logo.svg" width="44" height="44" alt="">Ontology Engineering Series</a>
        <a href="index.html" lang="zh-CN" hreflang="zh-CN">简体中文</a>
        <a href="#choosing-a-volume">Choosing a volume</a>
        <a href="#main-book">01 · Ontology Engineering</a>
        <a href="#companion">02 · Ontology-Driven Intelligence</a>
        <a href="#reading-the-volumes-together">Reading both volumes</a>
        <a href="#run-the-examples">Lab exercises</a>
        <a href="#editions-and-downloads">Editions and downloads</a>
        <a href="#wechat-reader-group">WeChat reader group</a>
        <a href="#qq-group">QQ group</a>
        <a href="#authors-and-project-team">Authors and project team</a>
        <a href="#contributing">Contributing</a>
        <a href="#sources-and-licenses">Sources and licenses</a>
        <span class="nav-group">Chinese editions</span>
        <a href="{BOOKS[0]['pdf']}" download>Download PDF 01</a>
        <a href="{BOOKS[1]['pdf']}" download>Download PDF 02</a>
        <a href="{NAME}" download>Download lab ZIP</a>
        """
    part_titles = {part["id"]: part["title"] for part in parts}
    group_titles = {
        "part-00": "卷首",
        **part_titles,
        "part-99": "卷末",
    }
    output = [
        '<a class="nav-home" href="{}"><img src="{}" width="44" height="44" alt="">{}</a>'.format(
            html.escape(relative_link(current, OUT / "index.html"), quote=True),
            html.escape(relative_link(current, OUT / "images/logo.svg"), quote=True),
            "本体工程系列",
        ),
        '<a href="{}" lang="en" hreflang="en">English guide</a>'.format(
            html.escape(relative_link(current, OUT / "README.en.html"), quote=True)
        ),
    ]
    practice = current.is_relative_to(OUT / "book/practice")
    for v in (reversed(BOOKS) if practice else BOOKS):
        href = relative_link(current, OUT / v["contents"])
        pdf = relative_link(current, OUT / v["pdf"])
        n = v["volume"]
        output.append(f'<a class="volume" href="{href}">{n}｜{v["label"]} · {v["title"]}</a>')
        output.append(f'<a class="download" href="{pdf}" download>↓ 下载 {n} PDF</a>')
    lab = relative_link(current, OUT / "examples/lab/README.html")
    kit = relative_link(current, OUT / NAME)
    versions = relative_link(current, OUT / "index.html") + "#下载与版本"
    output.extend([f'<a class="volume" href="{lab}">本体工程实验室</a>',
                   f'<a class="download" download href="{kit}">↓ 下载实验包 ZIP</a>',
                   f'<a href="{versions}">下载与历史版本</a>'])
    if current in (OUT / "index.html", OUT / "README.html"):
        output.extend(['<a href="#两册对读">两册对读</a>', '<a href="#微信读者群">微信读者群</a>',
                       '<a href="#qq群">QQ群</a>'])
    latest = OUT / "book/practice/v216"
    edition = json.loads((BOOK / "practice/v216/manifest.json").read_text(encoding="utf-8"))
    if current.parent == latest:
        output = [f'<a class="nav-home" href="../../../index.html">本体工程系列</a>',
                  '<a class="volume" href="README.html">02 ｜ 本体驱动智能 · V2.16</a>',
                  f'<a download href="../../../{edition["pdf"]}">下载 V2.16 PDF · 360 页</a>',
                  '<a href="../README.html">首发版与对读练习</a>',
                  f'<a href="{lab}">本体工程实验室</a>']
        for entry in edition["items"]:
            target = Path(entry["path"]).with_suffix(".html").name
            active = ' aria-current="page"' if target == current.name else ""
            output.append(f'<a href="{target}"{active}>{html.escape(entry["title"])}</a>')
        return "".join(output)
    output.append(f'<a class="volume" href="{relative_link(current, latest / "README.html")}">02 新版 · V2.16</a>')
    if practice:
        companion = json.loads((BOOK / "practice/manifest.json").read_text(encoding="utf-8"))
        output.append('<span class="nav-group">02 ｜ 企业进阶篇</span>')
        output.append('<a href="00-卷首.html">自序、编者按与前言</a>')
        for chapter in companion["chapters"]:
            target = Path(chapter["path"]).with_suffix(".html")
            active = ' aria-current="page"' if target.name == current.name else ""
            output.append(
                f'<a href="{html.escape(target.as_posix(), quote=True)}"{active}>'
                f'<span class="nav-number">{chapter["chapter"]:02}</span>'
                f'{html.escape(chapter["title"])}</a>'
            )
        output.append('<a class="nav-group" href="appendix.html">附录 A—C</a>')
        output.append('<a href="references.html">参考文献</a>')
        output.append('<a href="thanks.html">致谢</a>')
        output.append('<a href="LICENSE.html">本册使用说明</a>')
        return "".join(output)
    output.append('<span class="nav-group">01 ｜ 基础与实战篇</span>')
    grouped: dict[str, list[dict]] = {}
    for item in items:
        if item["kind"] == "front":
            group = "part-00"
        elif item["kind"] == "back":
            group = "part-99"
        else:
            group = f"part-{item['part']:02d}"
        grouped.setdefault(group, []).append(item)
    directory = html.escape(relative_link(current, OUT / "book" / "目录.html"), quote=True)
    for group, group_items in grouped.items():
        number = int(group.split("-")[-1])
        label = group_titles[group]
        if 1 <= number <= 7:
            label = f"第{'一二三四五六七'[number - 1]}篇　{label}"
        # Use the rendered heading ID. The site check validates every anchor.
        anchor = re.sub(r"[^\w\s-]", "", label.lower())
        anchor = re.sub(r"\s+", "-", anchor)
        output.append(f'<a class="nav-group" href="{directory}#{anchor}">{html.escape(label)}</a>')
        for item in group_items:
            target = OUT / "book" / Path(item["path"]).with_suffix(".html")
            active = ' aria-current="page"' if target == current else ""
            output.append(
                '<a href="{}"{}><span class="nav-number">{}</span>{}</a>'.format(
                    html.escape(relative_link(current, target), quote=True),
                    active,
                    html.escape(str(item["number"])) if item["kind"] in {"chapter", "appendix"} else "",
                    html.escape(item_label(item)),
                )
            )
    return "\n".join(output)


def validate_guide(source: Path, markup: str, items: list[dict]) -> None:
    """Check the README itself before the sidebar adds its own chapter links."""
    guide = Links()
    guide.feed(markup)
    companion = json.loads((BOOK / "practice/manifest.json").read_text(encoding="utf-8"))
    required = {"images/logo.svg", "README.html" if source.stem == "README.en" else "README.en.html"}
    for volume in BOOKS:
        required.update([SITE + volume["pdf"], volume["cover"]])
    required.update({NAME, "images/qq-group.webp", "images/wechat-group.jpg", "https://qm.qq.com/q/JslKg0rYEQ"})
    required.update("book/" + Path(item["path"]).with_suffix(".html").as_posix() for item in items)
    required.update("book/practice/v216/" + Path(ch["path"]).with_suffix(".html").as_posix() for ch in companion["chapters"])
    missing = required.difference(unquote(href) for href in guide.hrefs)
    if missing:
        raise ValueError(f"{source.name} is missing guide links: {sorted(missing)}")


def render(source: Path, destination: Path, book_title: str, parts: list[dict], items: list[dict]) -> None:
    process = subprocess.run(
        ["pandoc", "--from=gfm", "--to=html5", "--lua-filter", str(FILTER)],
        input=source.read_text(encoding="utf-8"),
        text=True,
        capture_output=True,
        check=True,
    )
    if source in (ROOT / "README.md", ROOT / "README.en.md"):
        validate_guide(source, process.stdout, items)
    destination.parent.mkdir(parents=True, exist_ok=True)
    article = enhance(source, process.stdout)
    title = title_of(source)
    css = relative_link(destination, OUT / "style.css")
    nav = navigation(destination, book_title, parts, items)
    icon = html.escape(relative_link(destination, OUT / "images/logo.svg"), quote=True)
    footer = "本体工程系列 · 广州启明致远 · " + BOOKS[0]["edition"]
    if source.is_relative_to(BOOK) and source not in (BOOK / "目录.md", BOOK / "practice/README.md"):
        if source.is_relative_to(BOOK / "practice"):
            footer = "02｜企业进阶篇 · 《本体驱动智能》 · 马金龙 编著 · 底稿 V2.13 · <a href='LICENSE.html'>使用说明</a>"
        else:
            footer = "01｜基础与实战篇 · 《本体工程》 · 袁梦伟、马金龙 著 · 广州启明致远"
        credits = relative_link(destination, OUT / "index.html") + "#作者与项目团队"
        footer = f'首发版署名 · {footer} · <a href="{credits}">在线版编著名单</a>'
    article_class = ' class="practice"' if source.is_relative_to(BOOK / "practice") else ""
    english = source == ROOT / "README.en.md"
    volume = BOOKS[int(source.is_relative_to(BOOK / "practice"))]
    page_title = f"{title} · {volume['title']}" if source.is_relative_to(BOOK) and volume["title"] not in title else title
    description = "本体工程系列 · 基础与实战篇《本体工程》、企业进阶篇《本体驱动智能》与配套实验室"
    home = relative_link(destination, OUT / "index.html")
    materials = relative_link(destination, OUT / "examples/lab/README.html")
    reader_js = relative_link(destination, OUT / "scripts/reader.js")
    root = relative_link(destination, OUT)
    if source.is_relative_to(BOOK / "practice"):
        description = "《本体驱动智能》V2.13 协作修订稿。请参阅企业进阶篇独立使用说明。"
        if source.parent.name == "v216":
            description = "《本体驱动智能》V2.16 交稿版。马金龙、袁梦伟、徐志坚、谢睿编著。"
            footer = description + ' <a href="../LICENSE.html">使用说明</a>'
            page_title += " · V2.16"
    if english:
        page_title = f"{title} · English guide"
        description = "English guide to two Chinese volumes on ontology engineering, their chapters and the shared lab."
        home, materials = "README.en.html", "#editions-and-downloads"
        footer = "Ontology Engineering Series · VENAEON · " + BOOKS[0]["edition"]
    page_kind = "home" if source == ROOT / "README.md" or english else "reader"
    local_title = "This page" if english else "本页目录"
    find = "Search Chinese text" if english else "搜索全书"
    document = f"""<!doctype html>
<html lang="{'en' if english else 'zh-CN'}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <link rel="icon" type="image/svg+xml" href="{icon}">
  <meta name="description" content="{html.escape(description)}">
  <title>{html.escape(page_title)}</title>
  <link rel="stylesheet" href="{html.escape(css, quote=True)}">
</head>
<body class="{page_kind}" data-root="{root}/">
  <script src="{reader_js}" defer></script>
  <a class="skip" href="#content">{'Skip to content' if english else '跳到正文'}</a>
  <div class="layout">
    <nav aria-label="{'Guide sections' if english else '全书章节'}" class="sidebar">{nav}</nav>
    <div class="mobile-tools">
      <details>
        <summary>{'Contents' if english else '目录与下载'}</summary>
        <nav class="sidebar" aria-label="{'Sections and downloads' if english else '章节与文件'}">{nav}</nav>
      </details>
      <a href="{html.escape(home, quote=True)}">{'English guide' if english else '本体工程系列'}</a>
      <a href="{html.escape(materials, quote=True)}">{'Downloads' if english else '实验室'}</a>
    </div>
    <main id="content">
      <div class="tools" hidden>
        <details id="local"><summary>{local_title}</summary><nav aria-label="{local_title}"></nav></details>
        <a id="resume" hidden>{'Resume' if english else '继续上次阅读'}</a>
        <button id="search" type="button">{find}</button>
        <progress max="1" value="0" aria-label="阅读进度"></progress>
      </div>
      <article{article_class}>{article}</article>
      <footer>{footer}</footer>
    </main>
  </div>
  <script>
    const menu = document.querySelector(".mobile-tools details");
    menu.addEventListener("click", e => {{
      if (e.target.closest("a")) menu.open = false;
    }});
    menu.addEventListener("keydown", e => {{
      if (e.key === "Escape") {{
        menu.open = false;
        menu.querySelector("summary").focus();
      }}
    }});
  </script>
</body>
</html>
"""
    destination.write_text(document, encoding="utf-8")


def validate_links(html_files: list[Path]) -> None:
    broken = []
    parsed_pages = {}
    for page in html_files:
        parser = Links()
        parser.feed(page.read_text(encoding="utf-8"))
        parsed_pages[page.resolve()] = parser
    for page in html_files:
        parser = parsed_pages[page.resolve()]
        for href in parser.hrefs:
            parsed = urlsplit(href)
            if parsed.hostname == "chatgpt.com" and parsed.path.startswith("/c/"):
                broken.append(f"{page.relative_to(OUT)} -> private review conversation")
                continue
            if parsed.scheme or parsed.netloc:
                continue
            target = (page.parent / unquote(parsed.path)).resolve() if parsed.path else page.resolve()
            if target.is_dir():
                target /= "index.html"
            if not target.is_file() or not target.is_relative_to(OUT.resolve()):
                broken.append(f"{page.relative_to(OUT)} -> {href}")
            elif parsed.fragment and target.suffix == ".html":
                target_parser = parsed_pages.get(target)
                if target_parser is None or unquote(parsed.fragment) not in target_parser.ids:
                    broken.append(f"{page.relative_to(OUT)} -> {href} (missing fragment)")
    if broken:
        raise ValueError("Broken site links: " + "; ".join(broken))


def copy_assets(tracked: list[Path]) -> list[Path]:
    asset_roots = {"books", "book", "examples", "references", "scripts", "figures", "images"}
    # Online errata can postdate the PDF. Publish its original kit alongside it.
    root_files = {"LICENSE", "NOTICE", "requirements.txt", "ontology-book.pdf",
                  EDITION + ".zip", "verify_materials.py"}
    html_files = []
    for source in tracked:
        relative = source.relative_to(ROOT)
        if source.suffix == ".md":
            continue
        if relative.parts[0] not in asset_roots and relative.as_posix() not in root_files:
            continue
        destination = OUT / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, destination)
        if source.suffix == ".html":
            html_files.append(destination)
    return html_files


def main() -> None:
    if shutil.which("pandoc") is None:
        raise SystemExit("pandoc is required to build the reading site")
    subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "check_publication_files.py")],
        check=True,
        stdout=subprocess.DEVNULL,
    )
    book_title, parts, items = book_manifest()
    tracked = tracked_files()
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    shutil.copy2(ROOT / "scripts" / "style.css", OUT / "style.css")
    (OUT / ".nojekyll").touch()
    sources = [ROOT / "README.md", ROOT / "README.en.md", ROOT / "CONTRIBUTING.md", ROOT / "先读我.md"]
    if any(source not in tracked for source in sources):
        raise ValueError("A required site source is not tracked")
    sources += sorted(path for path in tracked if path.suffix == ".md" and path.is_relative_to(BOOK))
    sources += sorted(path for path in tracked if path.suffix == ".md" and path.is_relative_to(ROOT / "references"))
    sources += sorted(path for path in tracked if path.suffix == ".md" and path.is_relative_to(ROOT / "examples"))
    for item in items:
        if BOOK / item["path"] not in sources:
            raise ValueError(f"Book source is not tracked: {item['path']}")
    html_files = []
    for source in sources:
        destination = OUT / source.relative_to(ROOT).with_suffix(".html")
        render(source, destination, book_title, parts, items)
        html_files.append(destination)
    shutil.copy2(OUT / "README.html", OUT / "index.html")
    html_files.append(OUT / "index.html")
    html_files.extend(copy_assets(tracked))
    build_lab(OUT, tracked)
    search_index(OUT)
    for directory in sorted(path for path in OUT.rglob("*") if path.is_dir()):
        page = directory / "index.html"
        if page.exists():
            continue
        items_html = []
        for child in sorted(directory.iterdir()):
            if child.name == "index.html" or child.name.startswith("."):
                continue
            label = child.name + ("/" if child.is_dir() else "")
            items_html.append(f'<li><a href="{html.escape(child.name, quote=True)}">{html.escape(label)}</a></li>')
        css = relative_link(page, OUT / "style.css")
        home = relative_link(page, OUT / "index.html")
        page.write_text(
            '<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width, initial-scale=1">'
            f'<title>资料目录 · {html.escape(book_title)}</title><link rel="stylesheet" href="{html.escape(css, quote=True)}">'
            '</head><body><main><article>'
            f'<p><a href="{html.escape(home, quote=True)}">返回全书首页</a></p>'
            f'<h1>{html.escape(directory.relative_to(OUT).as_posix())}</h1><ul>{"".join(items_html)}</ul>'
            '</article></main></body></html>',
            encoding="utf-8",
        )
        html_files.append(page)
    validate_links(html_files)
    # Count the rendered elements too. A missing blank line can turn a table
    # into plain text even when all the original Markdown rows are present.
    practice = OUT / "book/practice"
    pages = [practice / f"{n:02}.html" for n in range(1, 15)]
    body = "\n".join(page.read_text(encoding="utf-8") for page in [*pages, practice / "appendix.html"])
    for tag, count in (("table", 132), ("tr", 892), ("pre", 45)):
        if len(re.findall(rf"<{tag}\b", body)) != count:
            raise ValueError(f"Unexpected number of rendered practice elements: {tag}")
    if body.count('class="volume-number"') != 14 or body.count('class="chapter-display"') != 80:
        raise ValueError("Review practice headings and figure captions")
    print(f"Site built: {len(html_files)} HTML pages, all local links and anchors resolve")


if __name__ == "__main__":
    main()
