"""Typeset both volumes offline from the current Markdown, then freeze the release fingerprints."""
import argparse
import base64
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from io import BytesIO
import json
import math
import os
import re
import subprocess
from urllib.parse import quote, unquote, urlsplit

from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright
import pymupdf as fitz
import qrcode

from series import BOOK, ROOT, SITE, source_digest, volumes

WORK = ROOT / "dist" / "series"
LAB = SITE + "examples/lab/README.html"
KIT = json.loads((BOOK / "manifest.json").read_text())["online_revision"]


def artwork(first):
    """Two projections of a network, a folded surface and linked planes."""
    items = ['<svg viewBox="0 0 940 550" xmlns="http://www.w3.org/2000/svg">']
    ice = "#96dfff" if first else "#7de8d2"
    glow = "#b4fff7" if first else "#e0ff99"

    def line(points, color, width, opacity):
        pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in points)
        items.append(f'<polyline points="{pts}" stroke="{color}" fill="none" '
                     f'stroke-width="{width}" opacity="{opacity}"/>')

    def dot(point, radius, color, opacity=1):
        x, y = point
        items.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{radius}" fill="{color}" opacity="{opacity}"/>')

    for x in range(0, 960, 40):
        for y in range(25, 540, 40):
            dot((x, y), 1, ice, .34)

    if first:
        def f(i, j):
            u, t = i / 12, j / 40
            return (470 + u * 480 + (t - .5) * 85,
                    289 + 184*t - 206*math.sin(abs(u)*1.96)
                    + 87*math.sin(3*u + 4*t - 1) + u*42)
        for j in range(41):
            line([f(i/4, j) for i in range(-56, 57)], ice, 1.25, .28 + .015*j)
        for i in range(-13, 14):
            line([f(i, j) for j in range(41)], ice, 1, .48)
        nodes = [(-10, 31), (-8, 9), (-6, 28), (-3, 11), (0, 22), (2, 5),
                 (4, 34), (7, 12), (8, 31), (10, 21)]
        for a, b in [(0,1),(1,2),(2,3),(3,4),(4,5),(4,6),(5,7),(6,7),(7,8),(7,9),(3,5),(1,3)]:
            line([f(*nodes[a]), f(*nodes[b])], glow, 2.7, .95)
        places = [f(*n) for n in nodes]
    else:
        def f(i, j, k):
            return (470 + (i-j)*43, 33 + (i+j)*14 + k*94)
        places = []
        for k in (2, 1, 0):
            corners = [f(i, j, k) for i, j in [(0,0),(10,0),(10,10),(0,10),(0,0)]]
            line(corners, ice, 2.5, .84)
            for i in range(21):
                line([f(i/2, j, k) for j in (0,10)], ice, 1, .36)
                line([f(j, i/2, k) for j in (0,10)], ice, 1, .36)
            for i, j in ((2, 2), (8, 3), (7, 8), (3, 8)):
                places.append(f(i, j, k))
                line([f(i, j, 0), f(i, j, 2)], glow, 1.6, .52)
            line(places[-4:] + [places[-4]], glow, 2.5, .95)
    for point in places:
        dot(point, 18, glow, .17)
        dot(point, 8.8, glow)
        dot(point, 3.9, "#ffffff")
    return "".join(items) + "</svg>"


def front(vol, other):
    first = vol["volume"] == "01"
    lab = BytesIO()
    qrcode.make(LAB, border=3, box_size=9).save(lab, format="PNG")
    uri = base64.b64encode(lab.getvalue()).decode()
    if first:
        lead = "沿着两次投标，做完一项本体工程"
        start = "初学时先读第 1—4 章，分清作品、版本和馆藏册，再跟着澄川数科核一行投标业绩。熟悉建模的读者可以从第 4 章试做，读到第 19、20 章再拆开看原件解析和事实抽取。"
        cross = "想知道同一种办法能否用在另一家企业，可以从第 28 章转到 02 册第 12 章。验收单只覆盖一部分工作，发票的哪几行能送审？"
        note = f'七篇 39 章　·　附录 A—F　·　<a href="{SITE}LICENSE">原项目许可</a>'
    else:
        lead = "从企业架构读到一次行动的责任"
        start = "读第 1 章，给每项交付分别标出到期日和验收状态。已有系统的团队可以先读第 8、9 章，追问一次超时后谁来查证。第 11—13 章分别讨论智能办公、财务会计和智能制造。"
        cross = "想从零搭起一个项目，请读 01 册第 1—4 章。想对比批准和执行的区别，可以从本册第 12 章的发票回到 01 册第 28 章，核对原来的业务请求。"
        note = f'底稿 V2.13　·　14 章协作修订稿　·　<a href="{SITE}book/practice/LICENSE.html">使用说明</a>'
    return f"""
    <div class="front">
      <div class="top">{vol['name']}<span>ONTOLOGY ENGINEERING</span></div>
      <div class="label"><b>{vol['volume']}</b>{vol['label']}</div>
      <div class="name">{vol['title']}</div><div class="tagline">{vol['subtitle']}</div>
      <div class="author">{vol['by']}</div>{artwork(first)}
      <div class="bottom">广州启明致远<span>VENAEON　 /　 2026.12</span></div>
    </div>
    <div class="intro">
      <div class="flag">{vol['name']}　{vol['volume']} ｜ {vol['label']}</div>
      <h1>从哪里开始</h1>
      <div class="brand">{lead}</div><p>{start}</p>
      <p class="guide-links"><a href="#toc">本册目录</a>　·　<a href="{SITE}{vol['contents']}">在线阅读</a>　·　{note}</p>
      <div class="box">
        <a href="{LAB}"><img src="data:image/png;base64,{uri}" alt="本体工程实验室"></a>
        <div><b>本体工程实验室</b><br>扫码或<a href="{LAB}">在线领题</a>，也可以另存
        <a href="{SITE}{KIT}.zip">{KIT}.zip</a>。<br>解压后读“开始实验.txt”。先留一份自己的判断，再查看参考结果。</div>
      </div>
      <div class="brand">另一本书怎样配合使用</div>
      <p>{cross}</p>
      <p><a href="{SITE}{other['contents']}">{other['volume']}｜{other['label']} ·《{other['title']}》</a>　
      <a href="{SITE}{other['pdf']}">下载 PDF</a><br>{other['subtitle']}　·　{other['by']}</p>
      <hr>
      <div class="small">{vol['by']}　·　广州启明致远<br>两册的章号、图表和资料来源分别编排。本册目录和书签可离线使用，跨册和实验链接需要联网。案例用于教学。<br>
      {vol['edition']}　·　<a href="{SITE}">utopian-yuan.github.io/ontology-book/</a></div>
    </div>"""


def part_name(vol, part):
    if not part:
        return "卷首"
    if vol["volume"] == "02":
        return "企业进阶篇" if part == 1 else "附录与文献"
    if part in (8, 9):
        return "附录" if part == 8 else "卷末"
    return "第" + "一二三四五六七"[part-1] + "篇　" + vol["parts"][part]


def toc(vol, pages):
    out = []
    last = -1
    for i, (_, title, part) in enumerate(vol["chapters"]):
        if last != part:
            if i == 0 or (vol["volume"] == "01" and part in (3, 6)):
                if i:
                    out.append('</div>')
                ident = '' if i else ' id="toc"'
                out.append(f'<div class="toc"{ident}><div class="flag">{vol["volume"]} ｜ {vol["label"]}</div>'
                           + ('<h1>目录</h1>' if not i else ''))
            out.append(f'<div class="group">{part_name(vol, part)}</div>')
            last = part
        out.append(f'<a class="row" href="#c{i}">{title}<span>{pages[i] if pages else "–"}</span></a>')
    return "".join(out) + "</div>"


def render_file(path):
    cmd = ["pandoc", "-f", "gfm", "-t", "html5", "--wrap=none", "--lua-filter",
           str(ROOT / "scripts/rewrite_links.lua"), str(path)]
    return BeautifulSoup(subprocess.check_output(cmd).decode(), "html.parser")


def prepare(vol):
    files = vol["chapters"]
    refs = {p.with_suffix(".html"): f"c{i}" for i, (p, _, _) in enumerate(files)}
    with ThreadPoolExecutor(max_workers=5) as pool:
        chapters = list(pool.map(render_file, (p for p, _, _ in files)))
    anchors = {}
    for i, soup in enumerate(chapters):
        for k, tag in enumerate(soup.select("[id]")):
            key = (f"c{i}", tag["id"])
            tag["id"] = anchors[key] = f"c{i}-{k}"
    body = []
    for i, (soup, (path, title, part)) in enumerate(zip(chapters, files)):
        soup.h1.string = title
        if vol["volume"] == "02":
            credit = soup.h1.find_next_sibling("p")
            if credit and "马金龙 编著" in credit.text:
                credit.decompose()
            if soup.hr:
                nav = soup.find_all("hr")[-1]
                if nav.find_next_sibling("p") and "企业进阶篇目录" in nav.find_next_sibling("p").text:
                    nav.find_next_sibling("p").decompose()
                    nav.decompose()
        for node in soup.select("a[href]"):
            link = urlsplit(node["href"])
            if link.scheme or link.netloc:
                node["href"] = quote(node["href"], safe="/:?&%=#@+,;()$!~-")
                continue
            file = (path.parent / unquote(link.path)).resolve() if link.path else path.with_suffix(".html")
            if file in refs:
                dest = refs[file]
                node["href"] = "#" + (anchors[dest, unquote(link.fragment)] if link.fragment else dest)
            elif file == BOOK / ("目录.html" if vol["volume"] == "01" else "practice/README.html") and not link.fragment:
                node["href"] = "#toc"
            else:
                target = file.relative_to(ROOT).as_posix()
                node["href"] = SITE + quote(target) + (("#" + quote(unquote(link.fragment))) if link.fragment else "")
        for img in soup.select("img"):
            local = (path.parent / unquote(img["src"])).resolve()
            if not local.is_relative_to(BOOK) or not local.is_file():
                raise ValueError(local)
            img["src"] = local.as_uri()
        for detail in soup.select("details"):
            detail["open"] = ""
        for table in soup.select("table"):
            if len(table.select("th")) >= 5 or len(table.text) > 430:
                table["class"] = ["dense"]
            before = table.find_previous_sibling("p")
            if before and re.match(r"^表[A-C0-9]+-\d+ ", before.get_text(strip=True)):
                wrapper = soup.new_tag("div", attrs={"class": "chapter-display"})
                table.wrap(wrapper)
                before.extract()
                before.string = before.get_text()
                wrapper.append(before)
        for node in soup.select("a[id]:empty"):
            parent = node.parent
            if parent.name == "p" and not parent.get_text(strip=True):
                after = parent.find_next_sibling()
                if after:
                    after.insert(0, node.extract())
                    parent.decompose()
        for pre in soup.select("pre"):
            width = max((sum(1 if ord(c) < 128 else 2 for c in line)
                         for line in pre.get_text().splitlines()), default=1)
            if width > 82:
                pre["style"] = f"font-size:{max(7.2, 682/width):.2f}pt"
        for node in soup.select("p"):
            if node.text.strip() in {"广州启明致远", "袁梦伟、马金龙"}:
                node["style"] = "text-align:right"
        cls = "refs" if path.name == "references.md" else ""
        # Avoid residual notes or a lone return link on the final leaf of a section.
        if vol["volume"] == "01" and path.name.startswith(("13-", "20-", "31-", "F-")):
            cls += " compact"
        body.append(f'<div class="unit {cls}" id="c{i}"><div class="flag">{vol["volume"]} ｜ '
                    f'{part_name(vol, part)}</div>{soup}</div>')
    return "".join(body)


def paginate(browser, vol, other, proof):
    v = vol["volume"]
    css = (ROOT / "scripts/print.css").read_text()
    content = prepare(vol)
    page = browser.new_page()
    page.route("**/*", lambda route: route.continue_() if route.request.url.startswith(("file:", "data:")) else route.abort())
    html = WORK / f"{v}.html"
    pages = []
    for step in range(2):
        html.write_text(f'<!doctype html><html lang="zh-CN"><meta charset="utf-8"><style>{css}</style>'
                        f'<body class="v{v}">{front(vol, other)}{toc(vol, pages)}{content}</body></html>')
        page.goto(html.as_uri(), timeout=120000)
        page.evaluate('document.fonts.ready')
        broken = page.evaluate("""() => [...document.images].filter(i=> !i.complete || !i.naturalWidth).map(i=>i.src)""")
        if broken:
            raise ValueError(broken[:3])
        pdf = page.pdf(prefer_css_page_size=True, print_background=True, outline=True, tagged=True)
        doc = fitz.open("pdf", pdf)
        found = [link["page"] + 1 for p in list(doc.pages(2, 5 if v == "01" else 3))
                 for link in p.get_links() if link.get("page", -1) >= 0]
        print(v, step, "pages", len(doc), "chapter starts", found, "bookmarks", len(doc.get_toc()), flush=True)
        if len(found) != len(vol["chapters"]) or (pages and pages != found):
            (WORK / f"{v}-debug.pdf").write_bytes(pdf)
            raise ValueError("Check TOC links and pagination")
        pages = found
    page.close()
    out = WORK / f"{v}-proof.pdf" if proof else ROOT / vol["pdf"]
    out.parent.mkdir(exist_ok=True)
    doc.set_metadata({"title": f'{vol["name"]} {v}｜{vol["label"]} ·《{vol["title"]}》',
                      "subject": vol["subtitle"], "author": vol["author"], "keywords": vol["edition"],
                      "creator": "本体工程系列 · 广州启明致远"})
    doc.save(out, garbage=3, deflate=True, use_objstms=1)
    cover = WORK / f"{v}.png" if proof else ROOT / vol["cover"]
    doc[0].get_pixmap(matrix=fitz.Matrix(1.25, 1.25)).save(cover)
    return {"file": vol["pdf"], "pages": len(doc), "bookmarks": len(doc.get_toc()),
            "starts": pages, "sha256": sha256(out.read_bytes()).hexdigest(),
            "cover_sha256": sha256(cover.read_bytes()).hexdigest(), "source_sha256": source_digest(vol)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--proof", action="store_true", help="Keep all outputs under dist/series")
    args = parser.parse_args()
    WORK.mkdir(parents=True, exist_ok=True)
    pair = volumes()
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=os.getenv("CHROMIUM"))
        index = [paginate(browser, vol, pair[1-i], args.proof) for i, vol in enumerate(pair)]
        browser.close()
    target = WORK if args.proof else ROOT / "books"
    (target / "series.json").write_text(json.dumps(index, ensure_ascii=False, indent=2) + "\n")


if __name__ == "__main__":
    main()
