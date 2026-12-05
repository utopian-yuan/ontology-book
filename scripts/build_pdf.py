"""Build the book PDF from manifest sources with Pandoc and XeLaTeX."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import subprocess
import tempfile
from datetime import date
from pathlib import Path
from urllib.parse import quote, unquote, urlsplit

from build_site import book_manifest


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "dist"
OUTPUT = OUT / "ontology-book.pdf"
HEADER = ROOT / "scripts" / "pdf_header.tex"
REPOSITORY = "https://github.com/utopian-yuan/ontology-book"
PART_NUMBERS = {
    1: "一",
    2: "二",
    3: "三",
    4: "四",
    5: "五",
    6: "六",
}


def walk(value):
    if isinstance(value, dict):
        yield value
        for child in value.values():
            yield from walk(child)
    elif isinstance(value, list):
        for child in value:
            yield from walk(child)


def read_ast(source: Path) -> dict:
    process = subprocess.run(
        ["pandoc", "--from=markdown+raw_tex+link_attributes", "--to=json", str(source)],
        check=True,
        capture_output=True,
        text=True,
    )
    return json.loads(process.stdout)


def local_target(url: str, source: Path) -> tuple[Path, urlsplit] | None:
    parsed = urlsplit(url)
    if parsed.scheme or parsed.netloc or not parsed.path:
        return None
    path = Path(unquote(parsed.path))
    target = path if path.is_absolute() else source.parent / path
    target = target.resolve()
    if not target.is_relative_to(ROOT):
        raise ValueError(f"Local link leaves the repository: {source.relative_to(ROOT)} -> {url}")
    return target, parsed


def github_url(target: Path, parsed: urlsplit, original: str) -> str:
    relative = target.relative_to(ROOT).as_posix()
    kind = "tree" if target.is_dir() or original.endswith("/") else "blob"
    url = f"{REPOSITORY}/{kind}/main/{quote(relative, safe='/')}"
    if parsed.fragment:
        url += "#" + quote(unquote(parsed.fragment), safe="-._~")
    return url


def svg_to_pdf(source: Path, temporary: Path) -> Path:
    converter = shutil.which("rsvg-convert")
    if converter is None:
        raise SystemExit(
            "SVG images require rsvg-convert; install librsvg or export the figure as PNG/PDF first"
        )
    digest = hashlib.sha256(str(source).encode("utf-8")).hexdigest()[:12]
    destination = temporary / "images" / f"{digest}.pdf"
    destination.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [converter, "-f", "pdf", "-o", str(destination), str(source)],
        check=True,
    )
    return destination


def rewrite_resources(
    ast: dict, source: Path, temporary: Path, book_targets: dict[Path, dict[str, str]]
) -> None:
    for node in walk(ast):
        if node.get("t") == "Image":
            target = node["c"][2]
            local = local_target(target[0], source)
            if local is None:
                continue
            image, _ = local
            if not image.is_file():
                raise ValueError(f"Missing image: {source.relative_to(ROOT)} -> {target[0]}")
            if image.suffix.lower() == ".svg":
                image = svg_to_pdf(image, temporary)
            elif image.suffix.lower() not in {".png", ".jpg", ".jpeg", ".pdf"}:
                raise ValueError(f"Unsupported PDF image format: {image.relative_to(ROOT)}")
            target[0] = str(image)
        elif node.get("t") == "Link":
            target = node["c"][2]
            local = local_target(target[0], source)
            if local is not None:
                target_path, parsed = local
                destination = book_targets.get(target_path, {}).get(unquote(parsed.fragment))
                target[0] = "#" + destination if destination else github_url(target_path, parsed, target[0])


def scope_identifiers(ast: dict, prefix: str) -> dict[str, str]:
    identifiers: dict[str, str] = {}
    for node in walk(ast):
        if node.get("t") == "Header":
            attribute = node["c"][1]
            old = attribute[0]
            if old:
                new = f"{prefix}-{old}"
                identifiers[old] = new
                attribute[0] = new
                if node["c"][0] == 1:
                    identifiers.setdefault("", new)
    for node in walk(ast):
        if node.get("t") == "Link":
            target = node["c"][2]
            if target[0].startswith("#"):
                fragment = unquote(target[0][1:])
                if fragment in identifiers:
                    target[0] = "#" + identifiers[fragment]
    return identifiers


def latex_escape(value: str) -> str:
    replacements = {
        "\\": r"\textbackslash{}",
        "&": r"\&",
        "%": r"\%",
        "$": r"\$",
        "#": r"\#",
        "_": r"\_",
        "{": r"\{",
        "}": r"\}",
        "~": r"\textasciitilde{}",
        "^": r"\textasciicircum{}",
    }
    return "".join(replacements.get(character, character) for character in value)


def raw_latex(value: str) -> dict:
    return {"t": "RawBlock", "c": ["latex", value]}


def keep_captions_with_content(blocks: list[dict]) -> list[dict]:
    result = []
    for index, block in enumerate(blocks):
        if block["t"] == "Header" and block["c"][0] == 1:
            title = block["c"][2]
            if title and title[-1]["t"] == "Str":
                # Keep a short Chinese title ending together on wrapped headings.
                ending = re.search(r"^与[一-鿿]{2,8}$|[一-鿿]{2,4}$", title[-1]["c"])
                if ending:
                    word = ending.group()
                    prefix = title[-1]["c"][:ending.start()]
                    title[-1:] = ([{"t": "Str", "c": prefix}] if prefix else [])
                    title.extend([
                        {"t": "RawInline", "c": ["latex", r"\mbox{"]},
                        {"t": "Str", "c": word},
                        {"t": "RawInline", "c": ["latex", "}"]},
                    ])
        if block["t"] == "Para":
            inlines = block["c"]
            if (len(inlines) >= 3 and inlines[0]["t"] == "Image"
                    and inlines[1]["t"] == "LineBreak" and inlines[2].get("c") == "图"):
                result.extend([raw_latex(r"\begin{minipage}{\linewidth}"), block,
                               raw_latex(r"\end{minipage}\par")])
                continue
            if inlines and inlines[0].get("c") == "表" and index + 1 < len(blocks):
                if blocks[index + 1]["t"] == "Table":
                    result.append(raw_latex(r"\Needspace{6\baselineskip}"))
        result.append(block)
    return result


def combine_book(title: str, parts: list[dict], items: list[dict], temporary: Path) -> Path:
    part_titles = {part["number"]: part["title"] for part in parts}
    blocks: list[dict] = []
    current_part = None
    api_version = None
    documents = {}
    book_targets = {}
    for item in items:
        source = ROOT / "book" / item["path"]
        if not source.is_file():
            raise ValueError(f"Missing book source: {source.relative_to(ROOT)}")
        ast = read_ast(source)
        documents[source] = ast
        book_targets[source] = scope_identifiers(ast, item["id"])
    for item in items:
        part = item["part"]
        if part in part_titles and part != current_part:
            heading = f"第{PART_NUMBERS[part]}部分　{part_titles[part]}"
            escaped = latex_escape(heading)
            blocks.append(raw_latex(f"\\chapter*{{{escaped}}}\n\\addcontentsline{{toc}}{{chapter}}{{{escaped}}}"))
            current_part = part
        elif blocks:
            blocks.append(raw_latex("\\clearpage"))
        source = ROOT / "book" / item["path"]
        ast = documents[source]
        if api_version is None:
            api_version = ast["pandoc-api-version"]
        rewrite_resources(ast, source, temporary, book_targets)
        formatted = keep_captions_with_content(ast["blocks"])
        # Chapter extracts link back to these names when the full book is repaginated.
        heading_index = next(i for i, block in enumerate(formatted) if block["t"] == "Header")
        formatted.insert(heading_index + 1, raw_latex(r"\hypertarget{book-entry-" + item["id"] + "}{}"))
        blocks.extend(formatted)
    document = {
        "pandoc-api-version": api_version,
        "meta": {},
        "blocks": blocks,
    }
    destination = temporary / "book.json"
    destination.write_text(json.dumps(document, ensure_ascii=False), encoding="utf-8")
    return destination


def available_fonts() -> set[str]:
    executable = shutil.which("fc-list")
    if executable is None:
        return set()
    output = subprocess.check_output([executable, "-f", "%{family}\n"], text=True)
    return {family.strip() for line in output.splitlines() for family in line.split(",") if family.strip()}


def choose_font(requested: str | None, candidates: list[str], fonts: set[str], label: str) -> str:
    if requested:
        return requested
    for candidate in candidates:
        if candidate in fonts:
            return candidate
    raise SystemExit(
        f"No {label} font found. Install a CJK font or pass the matching font family name explicitly."
    )


def pdf_page_count(path: Path) -> int | None:
    executable = shutil.which("pdfinfo")
    if executable is None:
        return None
    output = subprocess.check_output([executable, str(path)], text=True)
    match = re.search(r"^Pages:\s+(\d+)$", output, re.MULTILINE)
    return int(match.group(1)) if match else None


def build(args: argparse.Namespace) -> None:
    for executable in ("pandoc", "xelatex"):
        if shutil.which(executable) is None:
            raise SystemExit(f"{executable} is required to build the PDF")
    if not HEADER.is_file():
        raise SystemExit(f"Missing PDF header template: {HEADER.relative_to(ROOT)}")
    fonts = available_fonts()
    cjk = choose_font(
        args.cjk_font,
        ["Noto Serif CJK SC", "Source Han Serif SC", "Songti SC", "STSong"],
        fonts,
        "Chinese serif",
    )
    sans = choose_font(
        args.sans_font,
        ["Noto Sans CJK SC", "Source Han Sans SC", "PingFang SC", "Heiti SC", "STHeiti"],
        fonts,
        "Chinese sans-serif",
    )
    mono = choose_font(
        args.mono_font,
        ["Noto Sans Mono CJK SC", "Sarasa Mono SC", "Noto Sans Mono CJK JP", "Noto Sans CJK SC", "Heiti SC", "STHeiti"],
        fonts,
        "Chinese monospace",
    )
    latin = choose_font(
        args.latin_font,
        [
            "TeX Gyre Termes",
            "Times New Roman",
            "Libertinus Serif",
            "Noto Serif",
            "Liberation Serif",
            "DejaVu Serif",
            "Noto Serif CJK SC",
        ],
        fonts,
        "Latin serif",
    )
    latin_mono = choose_font(
        args.latin_mono_font,
        [
            "TeX Gyre Cursor",
            "Menlo",
            "DejaVu Sans Mono",
            "Courier New",
            "Noto Sans Mono",
            "Liberation Mono",
            "Noto Sans Mono CJK SC",
        ],
        fonts,
        "Latin monospace",
    )
    title, parts, items = book_manifest()
    OUT.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="ontology-book-pdf-") as directory:
        temporary = Path(directory)
        source = combine_book(title, parts, items, temporary)
        command = [
            "pandoc",
            str(source),
            "--from=json",
            "--to=pdf",
            "--pdf-engine=xelatex",
            "--standalone",
            "--toc",
            "--toc-depth=2",
            "--include-in-header",
            str(HEADER),
            "--metadata",
            f"title={title}",
            "--metadata",
            "subtitle=中文开源书初稿 · 业务建模与章节实验",
            "--metadata",
            f"author={args.author}",
            "--metadata",
            f"date={date.today().isoformat()}",
            "--metadata",
            "lang=zh-CN",
            "--variable",
            "documentclass=report",
            "--variable",
            "fontsize=11pt",
            "--variable",
            "papersize=a4",
            "--variable",
            "geometry:margin=2.2cm",
            "--variable",
            "linestretch=1.12",
            "--variable",
            f"mainfont={latin}",
            "--variable",
            f"CJKmainfont={cjk}",
            "--variable",
            f"CJKsansfont={sans}",
            "--variable",
            f"CJKmonofont={mono}",
            "--variable",
            f"monofont={latin_mono}",
            "--variable",
            "colorlinks=true",
            "--variable",
            "linkcolor=blue",
            "--variable",
            "urlcolor=blue",
            "--resource-path",
            str(ROOT),
            "--output",
            str(OUTPUT),
        ]
        subprocess.run(command, check=True)
    data = OUTPUT.read_bytes()
    if not data.startswith(b"%PDF-") or len(data) < 10_000:
        raise SystemExit("Pandoc did not produce a plausible PDF file")
    pages = pdf_page_count(OUTPUT)
    page_text = f", {pages} pages" if pages is not None else ""
    print(f"PDF built: {OUTPUT.relative_to(ROOT)} ({len(data) / 1024:.0f} KiB{page_text})")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--author", default="袁梦伟")
    parser.add_argument("--cjk-font")
    parser.add_argument("--sans-font")
    parser.add_argument("--mono-font")
    parser.add_argument("--latin-font")
    parser.add_argument("--latin-mono-font")
    build(parser.parse_args())


if __name__ == "__main__":
    main()
