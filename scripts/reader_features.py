"""Reading tools and exercises, also available when opening site/index.html from disk."""
import html
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import sys
import struct
import xml.etree.ElementTree as ET
from urllib.parse import unquote

from bs4 import BeautifulSoup

from build_lab import NAME, ROOT, REVISION, RELEASE
from series import SITE, volumes

BOOKS = volumes()

sys.path.insert(0, str(ROOT / "examples/lab"))
import workbench  # noqa: E402
from enterprise import ENTERPRISE  # noqa: E402


class Sections(HTMLParser):
    """Index text under the actual rendered heading id. Skip hidden solutions."""
    def __init__(self, title):
        super().__init__()
        self.sections = [["", title, ""]]
        self.hidden = []
        self.heading = False

    def handle_starttag(self, tag, attrs):
        if tag in {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta",
                   "param", "source", "track", "wbr"}:
            return
        if self.hidden or tag in {"details", "script", "style"} or "hidden" in dict(attrs):
            self.hidden.append(tag)
        if self.hidden:
            return
        if tag in {"h2", "h3"}:
            self.sections.append([dict(attrs).get("id", ""), "", ""])
            self.heading = True
        elif tag in {"p", "tr", "li", "td", "br"}:
            self.sections[-1][2] += " "

    def handle_endtag(self, tag):
        if self.hidden:
            if tag == self.hidden[-1]:
                self.hidden.pop()
            return
        if tag in {"h2", "h3"}:
            self.heading = False

    def handle_data(self, data):
        if not self.hidden:
            self.sections[-1][1 if self.heading else 2] += data


def search_index(out):
    entries = []
    manifest = json.loads((ROOT / "book/manifest.json").read_text(encoding="utf-8"))
    sources = [ROOT / "book" / item["path"] for item in manifest["items"]]
    sources += sorted((ROOT / "book/practice").glob("*.md"))
    sources += sorted((ROOT / "examples/lab").rglob("*.md"))
    for src in sources:
        rel = src.relative_to(ROOT).with_suffix(".html").as_posix()
        page = (out / rel).read_text(encoding="utf-8")
        article = page.split("<article", 1)[1].split(">", 1)[1].split("</article>", 1)[0]
        title = src.read_text(encoding="utf-8").splitlines()[0].lstrip("# ")
        sections = Sections(title)
        sections.feed(article)
        for anchor, heading, text in sections.sections:
            entries.append([rel + ("#" + anchor if anchor else ""), title, heading.strip(),
                            re.sub(r"\s+", " ", text).strip()])
    (out / "search-data.js").write_text("window.bookSections = " + json.dumps(entries, ensure_ascii=False)
                                        + ";\n", encoding="utf-8")


def study_home(article, english):
    """Keep the comparison and reading routes in the README as the source of truth."""
    start = "choosing-a-volume" if english else "两本书怎么选"
    tail = article[article.index(f'<h2 id="{start}"'):]
    heading = "Ontology Engineering Series" if english else "本体工程系列"
    if english:
        quick = ('<a href="index.html">简体中文</a><a href="#editions-and-downloads">Downloads</a>'
                 '<a href="#qq-group">QQ</a><a href="#wechat-reader-group">WeChat</a>')
        lab = f"Shared lab · {REVISION}"
        cases = "39 chapter exercises · 18 cases · 7 worksheets"
        download = "Download lab ZIP"
    else:
        quick = ('<a href="README.en.html">English</a><a href="#下载与版本">下载与版本</a>'
                 '<a href="#qq群">QQ群</a><a href="#微信读者群">微信读者群</a>')
        lab = f"本体工程实验室 · {REVISION}"
        cases = "39 章复算 · 18 个案例 · 7 份工作表"
        download = "下载实验包 ZIP"
    # The online bylines belong to the bilingual guides. Printed editions keep their metadata.
    guide = BeautifulSoup(article, "html.parser")
    bylines = guide.select("table .byline")
    if len(bylines) != len(BOOKS):
        raise ValueError("Expected one byline per volume in the README comparison table")
    cards = []
    for i, vol in enumerate(BOOKS):
        by = html.escape(bylines[i].get_text(" ", strip=True))
        n = vol["volume"]
        if english:
            label = ["Foundations & Practice", "Advanced Enterprise Applications"][i]
            title = ["Ontology Engineering", "Ontology-Driven Intelligence"][i]
            desc = ["Model a business problem and follow two bids from evidence to handover.",
                    "Review enterprise architecture and govern actions across industries."][i]
            count = ["39 chapters", "14 chapters"][i]
            action, read = f"Download PDF {n}", "Read online"
        else:
            label, title = vol["label"], vol["title"]
            desc = vol["subtitle"] + "<br>" + [
                "从零建模，跟着一家企业做完两次投标",
                "已有系统，查架构、授权和跨行业案例"][i]
            count = ["七篇 39 章", "14 章"][i]
            action, read = f"下载 {n} PDF", "在线阅读"
        cards.append(f"""
        <section class="series-card vol-{n}">
          <a class="jacket" href="{vol['contents']}"><img src="{vol['cover']}" alt="{n} {title}"></a>
          <div class="series-text">
            <div class="number">{n} ｜ {label}</div>
            <h2>{title}</h2><p>{desc}</p><small class="byline">{by}</small><small>{count}</small>
          </div>
          <div class="actions"><a download class="pdf" href="{vol['pdf']}">{action}</a>
            <a href="{vol['contents']}">{read} ↗</a></div>
        </section>""")
    return f"""
<header class="series-head">
  <div class="bookline">广州启明致远　 /　 VENAEON</div>
  <h1>{heading}</h1>
  <div class="quick">{quick}<a href="https://github.com/utopian-yuan/ontology-book">GitHub</a></div>
</header>
<div class="bookshelf">{''.join(cards)}</div>
<div class="shared-lab"><div><a href="examples/lab/README.html">{lab} ↗</a><small>{cases}</small></div>
<a download href="{NAME}">{download}</a></div>
{tail}"""


def bid_form():
    # Reuse the same signed teaching records and scoring code as chapter 4.
    # Do not put later briefs, the independent hand-off or the other drafts here.
    draft = workbench.score.read_draft("Z1-V2")
    findings = workbench.score.audit(draft)["rows"]
    cards = []
    for row, finding in zip(draft.rows, findings, strict=True):
        number, title, left, right, _ = row
        pages = "".join(
            f'<details><summary>{kind}　·　第 {page} 页</summary><p>{html.escape(draft.pages[page])}</p></details>'
            for page, kind in ((left, "合同"), (right, "验收")))
        radios = "".join(f'<label><input type="radio" name="line{number}" value="{s}" required> {s}</label>'
                         for s in ("确认", "退回", "待核"))
        ids = workbench.score.cited_ids(draft.pages[left], draft.pages[right])
        boxes = "".join(
            f'<label>{label}<input name="{key}{number}" data-label="{label}" '
            f'data-expected="{html.escape(ids[key])}" required pattern=".*\\S.*" autocomplete="off"></label>'
            for key, label in (("contract", f"第 {left} 页 · 合同号"), ("project", f"第 {left} 页 · 立项号"),
                               ("basis", f"第 {right} 页 · 所据合同号"), ("target", f"第 {right} 页 · 立项号")))
        cards.append(f"""
        <fieldset data-result="{finding['status']}">
        <legend>0{number}　{html.escape(title)}</legend>{pages}
        <div class="proof-ids">{boxes}</div>
        <div class="choice">{radios}</div>
        <label>判断依据与补查建议<input name="note{number}" required pattern=".*\\S.*"
          placeholder="写明相符或冲突之处，缺件交给谁查"></label>
        <p hidden class="verdict"><b></b><span></span>　{html.escape(finding['reason'])}</p>
        </fieldset>""")
    return f"""<form id="bid-desk"><h2 id="核对三行">在这里核对三行</h2>
    <p>逐页抄下编号，再给每行留一句依据。程序分别核对判断和四栏编号，理由请同事复读。第一次核对会在本页留存首答，重做后仍能取回。换人或离开前请另存并刷新页面。</p>
    {''.join(cards)}
    <button type="button" id="save-copy">另存答卷</button>
    <button class="begin" type="submit">核对本稿</button>
    <button type="button" id="first-copy" hidden>取回本页首答</button>
    <button type="reset">重做</button>
    <p id="summary" role="status"></p></form>"""


def comparison(caption, headers, rows):
    def cells(tag, values):
        return "".join(f"<{tag}>{html.escape(str(v))}</{tag}>" for v in values)
    body = "".join(f"<tr>{cells('td', row)}</tr>" for row in rows)
    return (f'<table class="observation" tabindex="0"><caption>{caption}</caption>'
            f'<thead><tr>{cells("th", headers)}</tr></thead><tbody>{body}</tbody></table>')


def evidence_panels(article):
    # Preserve the paper exercise. Only show measured results inside the two closed answers.
    trace = workbench.trace()
    by_page = workbench.compare()
    panels = [
        ("填完再对照这份记录", comparison("YS-B 第二页，同一处终验文字",
            ("试次", "区间", "声明引文", "实际截取", "候选值", "审核", "查询结果"),
            [(name, v["区间"], v["声明引文"], v["实际截取"], v["候选值"], v["审核"],
              "、".join(" ".join(hit) for hit in v["服务返回"]) or "空集") for name, v in trace.items()])),
        ("检查答复有没有越过证据", comparison("第三行所引的验收证明",
            ("稿件", "按名查档", "实际引页", "本行判断"),
            [(name, v["按项目名查档案"], v["按本稿页码取证"], v["核项目与范围"])
             for name, v in by_page.items()])),
    ]
    for question, panel in panels:
        label = f"<summary>{question}</summary>"
        if article.count(label) != 1:
            raise ValueError(f"请核对折叠题的位置 {question}")
        article = article.replace(label, label + panel)
    return article


def case_panels(article):
    # These are build-time results, available on file:// without Python or a service.
    for key in ENTERPRISE:
        result = workbench.experiment(key)
        if key == "pump":
            body = comparison("先数目标，再读校验结论", ("条件", "应查", "实查", "违规", "形状通过", "复核意见"),
                [(name, v["应查数"], v["选中数"], v["违规数"], "是" if v["形状通过"] else "否",
                  v["复核意见"]) for name, v in result.items()])
        elif key == "invoice":
            tabs = "".join(f'<option value="{i}">{name}</option>' for i, name in enumerate(result))
            outputs = "".join(f'<p {"hidden" if i else ""}>有效凭证　'
                              + "　".join(f"{line} 行 {', '.join(docs) or '缺证'}"
                                         for line, docs in val["逐行有效凭证"].items())
                              + f'<br>本次送审　<strong>{val["可送审金额（元）"]}'
                              + (' 元' if isinstance(val["可送审金额（元）"], int) else '')
                              + '</strong><br>支付状态　未查资金回执</p>'
                              for i, val in enumerate(result.values()))
            body = f'<div class="invoice"><label>从原题改一项　<select>{tabs}</select></label>{outputs}</div>'
        else:
            body = "<pre>" + html.escape(json.dumps(result, ensure_ascii=False, indent=2)) + "</pre>"
        panel = f'<details class="replay"><summary>写下预测后，查看本版程序输出</summary>{body}</details>'
        pos = article.index(f'id="{key}"')
        end = article.index("</pre>", pos) + len("</pre>")
        article = article[:end] + panel + article[end:]
    return article


def chapter_images(source, article):
    """Reserve the native aspect ratio without changing the print source."""
    def size(match):
        path = source.parent / unquote(html.unescape(match[1]))
        if path.suffix == ".svg":
            svg = ET.parse(path).getroot()
            width, height = svg.attrib["viewBox"].split()[-2:]
        elif path.suffix == ".png":
            with path.open("rb") as f:
                width, height = struct.unpack(">II", f.read(24)[16:24])
        else:
            return match[0]
        loading = "eager" if match.start() == first else "lazy"
        return f'<img width="{width}" height="{height}" loading="{loading}" decoding="async" src="{match[1]}"'

    first = article.find("<img")
    return re.sub(r'<img\s+src="([^"]+)"', size, article)


def enhance(source, article):
    rel = source.relative_to(ROOT).as_posix()
    if rel in ("README.md", "README.en.md"):
        article = study_home(article, rel == "README.en.md")
    elif rel == "examples/lab/教育标.md":
        article = article.replace('<div id="bid-desk">', bid_form() + "<div>")
    elif rel == "examples/lab/证据实验.md":
        article = evidence_panels(article)
    elif rel == "examples/lab/迁移练习.md":
        article = case_panels(article)
    if rel.startswith("book/") and "<img" in article:
        article = chapter_images(source, article)
    if re.fullmatch(r"book/practice/[0-9]{2}\.md", rel):
        key = ENTERPRISE[int(source.stem) - 1]
        marker = f'<p><a id="focus-{source.stem}"></a></p>'
        article = article.replace(marker, marker + f'<aside><a class="case-link" href="../../examples/lab/迁移练习.html#{key}">试做本章实验 ↗</a></aside>')
    # Use same-origin downloads, including when opened locally from disk.
    for asset in [*(rev + ".zip" for rev in RELEASE["labs"]), *(v["pdf"] for v in BOOKS)]:
        local = "../" * (len(Path(rel).parts) - 1) + asset
        pattern = r'href="' + re.escape(SITE) + r'([^"]+)"'
        article = re.sub(pattern, lambda m: f'download href="{local}"'
                         if unquote(m[1]) == asset else m[0], article)
    return article
