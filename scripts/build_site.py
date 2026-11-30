"""Build a small static Chinese reading site from the repository Markdown."""

from __future__ import annotations

import html
import os
import re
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
BOOK_TITLE = "本体驱动智能"


def tracked_files() -> list[Path]:
    """Build only from versioned files, never from local drafts or run output."""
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


def navigation(current: Path, chapters: list[Path]) -> str:
    parts = [
        '<a class="nav-home" href="{}">{}<span>中文开源书初稿</span></a>'.format(
            html.escape(relative_link(current, OUT / "index.html"), quote=True), BOOK_TITLE
        ),
        '<a href="{}">目录</a>'.format(
            html.escape(relative_link(current, OUT / "book" / "目录.html"), quote=True)
        ),
    ]
    for chapter in chapters:
        label = re.sub(r"^第\s*\d+\s*章[：　\s]*", "", title_of(chapter))
        number = chapter.name[:2]
        target = OUT / "book" / f"{chapter.stem}.html"
        active = ' aria-current="page"' if target == current else ""
        parts.append(
            '<a href="{}"{}><span class="nav-number">{}</span>{}</a>'.format(
                html.escape(relative_link(current, target), quote=True),
                active,
                number,
                html.escape(label),
            )
        )
    return "\n".join(parts)


def render(source: Path, destination: Path, chapters: list[Path]) -> None:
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
    nav = navigation(destination, chapters)
    document = f"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="本体驱动智能：中文开源书初稿与可复现实验">
  <title>{html.escape(title)} · {BOOK_TITLE}</title>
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


def main() -> None:
    if shutil.which("pandoc") is None:
        raise SystemExit("pandoc is required to build the reading site")
    subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "check_publication_files.py")],
        check=True,
        stdout=subprocess.DEVNULL,
    )
    tracked = tracked_files()
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    shutil.copy2(ROOT / "scripts" / "style.css", OUT / "style.css")
    (OUT / ".nojekyll").touch()
    chapters = sorted(path for path in tracked if path.parent == BOOK and re.fullmatch(r"[0-9]{2}-.*\.md", path.name))
    if len(chapters) != 15:
        raise ValueError("Expected exactly 15 chapter Markdown files")
    sources = [ROOT / "README.md", ROOT / "写作与开源方案.md", ROOT / "BOOK_PLAN.md", ROOT / "CONTRIBUTING.md"]
    if any(source not in tracked for source in sources):
        raise ValueError("A required site source is not tracked")
    sources += sorted(path for path in tracked if path.suffix == ".md" and path.parent == BOOK)
    sources += sorted(path for path in tracked if path.suffix == ".md" and path.parent == ROOT / "references")
    sources += sorted(path for path in tracked if path.suffix == ".md" and path.is_relative_to(ROOT / "examples"))
    html_files = []
    for source in sources:
        relative = source.relative_to(ROOT)
        destination = OUT / relative.with_suffix(".html")
        render(source, destination, chapters)
        html_files.append(destination)
    shutil.copy2(OUT / "README.html", OUT / "index.html")
    html_files.append(OUT / "index.html")
    shutil.copy2(ROOT / "requirements-ontology.txt", OUT / "requirements-ontology.txt")
    for path in tracked:
        if path.is_relative_to(ROOT / "examples") and path.suffix in {".py", ".json", ".ttl", ".rq", ".csv", ".txt"}:
            destination = OUT / path.relative_to(ROOT)
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, destination)
        elif path.parent == ROOT / "figures" and path.suffix == ".html":
            destination = OUT / path.relative_to(ROOT)
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, destination)
            html_files.append(destination)
        elif path.parent == ROOT / "images" and path.suffix == ".svg":
            destination = OUT / path.relative_to(ROOT)
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, destination)
    for directory in sorted(path for path in OUT.rglob("*") if path.is_dir()):
        page = directory / "index.html"
        if page.exists():
            continue
        items = []
        for child in sorted(directory.iterdir()):
            if child.name == "index.html" or child.name.startswith("."):
                continue
            label = child.name + ("/" if child.is_dir() else "")
            target = child.name + ("/" if child.is_dir() else "")
            items.append(f'<li><a href="{html.escape(target, quote=True)}">{html.escape(label)}</a></li>')
        css = relative_link(page, OUT / "style.css")
        home = relative_link(page, OUT / "index.html")
        page.write_text(
            '<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width, initial-scale=1">'
            f'<title>资料目录 · {BOOK_TITLE}</title><link rel="stylesheet" href="{html.escape(css, quote=True)}">'
            '</head><body><main><article>'
            f'<p><a href="{html.escape(home, quote=True)}">返回全书首页</a></p>'
            f'<h1>{html.escape(directory.relative_to(OUT).as_posix())}</h1><ul>{"".join(items)}</ul>'
            '</article></main></body></html>',
            encoding="utf-8",
        )
        html_files.append(page)
    validate_links(html_files)
    print(f"Site built: {len(html_files)} HTML pages, all local links and anchors resolve")


if __name__ == "__main__":
    main()
