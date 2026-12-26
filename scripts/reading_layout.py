"""Shared print settings and a measurement of the exported book.

The local chapter and volume composers read these point sizes. Measuring an
existing PDF needs only Python and Poppler (pdftotext with -layout).
"""
from __future__ import annotations

import argparse
from dataclasses import dataclass
import json
from pathlib import Path
import re
from statistics import mean, median
import subprocess


@dataclass(frozen=True)
class PrintStyle:
    width_mm: int = 210
    height_mm: int = 297
    margin_mm: int = 22
    bottom_mm: int = 21
    body_pt: int = 12
    leading: float = 21.25
    paragraph_gap: float = 8.0
    heading_before: tuple[int, ...] = (0, 16, 12)
    heading_after: tuple[int, ...] = (13, 9, 8)
    example_before: int = 12
    example_after: int = 8
    image_before: int = 8
    image_after: int = 4
    caption_leading: float = 15.5
    caption_before: float = 3.5
    caption_after: int = 11
    table_padding: float = 5.25
    table_leading_ratio: float = 1.46
    code_before: int = 7
    code_after: int = 10
    code_leading: float = 15.5
    exercise_leading: float = 20.5
    exercise_gap: int = 10


STYLE = PrintStyle()
PARTS = "一二三四五六七"
HAN = re.compile(r"[\u4e00-\u9fff]")


def _stats(pages: list[int], start: int, stop: int) -> dict:
    values = pages[start:stop]
    if not values:
        raise ValueError("Empty range of pages")
    return {
        "first": start + 1,
        "last": stop,
        "pages": len(values),
        "han": sum(values),
        "mean": round(mean(values), 1),
        "median": median(values),
        "p90": sorted(values)[(len(values) * 9 - 1) // 10],
    }


def measure(text: str) -> dict:
    """Count running text, captions, footnotes and tables, including part openers."""
    pages = text.split("\f")
    if pages and not pages[-1].strip():
        pages.pop()
    if not pages or any(not page.strip() for page in pages):
        raise ValueError("Empty PDF or a blank page in the export")
    counts = [len(HAN.findall(page)) for page in pages]
    starts = []
    appendix = None
    for i, page in enumerate(pages):
        first = re.sub(r"\s+", "", page.strip().splitlines()[0])
        part = re.fullmatch(r"第([一二三四五六七])篇0?(\d)", first)
        if part:
            n = len(starts) + 1
            if n > len(PARTS) or part[1] != PARTS[n - 1] or int(part[2]) != n:
                raise ValueError(f"Unexpected part on page {i + 1}")
            starts.append(i)
        if first.startswith("附录A中英术语表"):
            if appendix is not None:
                raise ValueError("Duplicate appendix opening")
            appendix = i
    if len(starts) not in (5, 6, 7) or appendix is None or appendix <= starts[-1]:
        raise ValueError(f"Cannot identify part ranges: {starts}, appendix {appendix}")
    ends = starts[1:] + [appendix]
    return {
        "total_pages": len(pages),
        "parts": [_stats(counts, a, b) for a, b in zip(starts, ends)],
        "first_five": _stats(counts, starts[0], ends[4]),
        "body": _stats(counts, starts[0], appendix),
        "per_page": counts,
    }


def inspect_pdf(path: Path) -> dict:
    data = subprocess.check_output(
        ["pdftotext", "-layout", "-enc", "UTF-8", str(path.resolve()), "-"]
    )
    return measure(data.decode("utf-8"))


def main() -> None:
    parser = argparse.ArgumentParser(description="核对书页范围及可提取汉字的分布")
    parser.add_argument("pdf", type=Path, nargs="?", default=Path("ontology-book.pdf"))
    parser.add_argument("--json", action="store_true", help="含逐页字数")
    args = parser.parse_args()
    data = inspect_pdf(args.pdf)
    if args.json:
        print(json.dumps(data, indent=2))
        return
    print(f"共 {data['total_pages']} 页，按篇首页至下一篇或附录 A 之前统计")
    for i, row in enumerate(data["parts"]):
        print(f"第{PARTS[i]}篇　{row['first']}—{row['last']} 页　平均 {row['mean']:.1f} 字／页")
    print(f"前五篇　平均 {data['first_five']['mean']:.1f} 字／页。篇内的图、表与代码页请结合实页复核。")


if __name__ == "__main__":
    main()
