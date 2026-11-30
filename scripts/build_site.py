"""Build the static Chinese reading site from tracked Markdown and book manifests."""

from __future__ import annotations

import html
import json
import os
import shutil
import subprocess
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit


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
    if sum(item["kind"] == "chapter" for item in items) != 24:
        raise ValueError("Expected exactly 24 chapters")
    if sum(item["kind"] == "project" for item in items) != 2:
        raise ValueError("Expected exactly 2 projects")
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
        elif tag in {"iframe", "img"}:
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
    if item["kind"] in {"chapter", "project", "appendix"}:
        return title.split("　", 1)[-1]
    return title


def navigation(current: Path, book_title: str, parts: list[dict], items: list[dict]) -> str:
    part_titles = {part["id"]: part["title"] for part in parts}
    group_titles = {
        "part-00": "卷首",
        **part_titles,
        "part-99": "卷末",
    }
    output = [
        '<a class="nav-home" href="{}">{}<span>中文开源书初稿</span></a>'.format(
            html.escape(relative_link(current, OUT / "index.html"), quote=True),
            html.escape(book_title),
        ),
        '<a href="{}">目录</a>'.format(
            html.escape(relative_link(current, OUT / "book" / "目录.html"), quote=True)
        ),
    ]
    grouped: dict[str, list[dict]] = {}
    for item in items:
        if item["part"] == 0:
            group = "part-00"
        elif item["part"] == 8:
            group = "part-99"
        else:
            group = f"part-{item['part']:02d}"
        grouped.setdefault(group, []).append(item)
    for group, group_items in grouped.items():
        output.append(f'<span class="nav-group">{html.escape(group_titles[group])}</span>')
        for item in group_items:
            target = OUT / "book" / Path(item["path"]).with_suffix(".html")
            active = ' aria-current="page"' if target == current else ""
            output.append(
                '<a href="{}"{}><span class="nav-number">{}</span>{}</a>'.format(
                    html.escape(relative_link(current, target), quote=True),
                    active,
                    html.escape(str(item["number"])),
                    html.escape(item_label(item)),
                )
            )
    return "\n".join(output)


def render(source: Path, destination: Path, book_title: str, parts: list[dict], items: list[dict]) -> None:
    process = subprocess.run(
        ["pandoc", "--from=gfm", "--to=html5", "--lua-filter", str(FILTER)],
        input=source.read_text(encoding="utf-8"),
        text=True,
        capture_output=True,
        check=True,
    )
    destination.parent.mkdir(parents=True, exist_ok=True)
    title = title_of(source)
    css = relative_link(destination, OUT / "style.css")
    nav = navigation(destination, book_title, parts, items)
    document = f"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="{html.escape(book_title)}；中文开源书初稿与可复现实验">
  <title>{html.escape(title)} · {html.escape(book_title)}</title>
  <link rel="stylesheet" href="{html.escape(css, quote=True)}">
</head>
<body>
  <a class="skip" href="#content">跳到正文</a>
  <div class="layout">
    <nav aria-label="全书章节" class="sidebar">{nav}</nav>
    <main id="content"><article>{process.stdout}</article>
      <footer>教学初稿 · 案例数据完全合成 · 技术与行业结论以正文所列证据范围为准</footer>
    </main>
  </div>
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
    asset_roots = {"book", "examples", "references", "scripts", "figures", "images"}
    root_files = {"LICENSE", "NOTICE", "requirements-ontology.txt"}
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
    sources = [ROOT / name for name in (
        "README.md", "写作与开源方案.md", "BOOK_PLAN.md", "CONTRIBUTING.md", "仓库重构计划.md"
    )]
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
    print(f"Site built: {len(html_files)} HTML pages, all local links and anchors resolve")


if __name__ == "__main__":
    main()
