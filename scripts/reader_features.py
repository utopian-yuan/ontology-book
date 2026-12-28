"""Reading tools and exercises, also available when opening site/index.html from disk."""
import html
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import sys

from build_lab import NAME, REVISION, ROOT

sys.path.insert(0, str(ROOT / "examples/lab"))
import workbench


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


def study_home(article):
    # Keep the repository's long tables as native details. Give the web reader
    # a shorter path to the first task and the three independent entrances.
    tail = article[article.index('<h2 id="动手实验"'):]
    return f"""
<header class="cover">
  <div class="bookline">广州启明致远　 / 　{REVISION}　在线试读</div>
  <h1>本体工程</h1>
  <p class="sub">从业务语义到可信智能系统</p>
  <p class="by">袁梦伟　马金龙　著</p>
  <img src="images/logo.svg" alt="翻开的书页与本体关系" width="146" height="146">
</header>
<section class="entry">
  <div class="bookline">第一份委托　 / 　教育标初审</div>
  <h2 id="从哪里开始">合同和验收报告都是真的，<br>这一行能计分吗？</h2>
  <p>小周交来三行申报，六页证明。沿着页码查一遍，看看每一行的两份材料说的是不是同一个项目。</p>
  <a class="begin" href="examples/lab/教育标.html">开始核稿　→</a> <span>约 30 分钟 · 无需安装</span>
</section>
<nav class="paths" aria-label="学习路线">
  <a href="book/00-如何使用本书.html"><small>01　主书</small><b>从零学建模</b><span>跟随一家企业做两次投标</span></a>
  <a href="book/practice/README.html"><small>02　进阶读本</small><b>换个行业试一试</b><span>马金龙《本体驱动智能》</span></a>
  <a href="examples/lab/README.html"><small>03　实验室</small><b>动手改一个条件</b><span>逐章复算，带走七份工作表</span></a>
</nav>
<p class="quick"><a href="#下载与版本">下载与版本</a>　<a href="#微信读者群">微信读者群</a>　<a href="README.en.html">English</a>　<a href="https://github.com/utopian-yuan/ontology-book">GitHub</a></p>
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
    for key in ("delay", "scope", "batch", "pump", "timeout", "retrieval", "invoice", "tool", "pilot"):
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


def enhance(source, article):
    rel = source.relative_to(ROOT).as_posix()
    if rel == "README.md":
        article = study_home(article)
    elif rel == "examples/lab/教育标.md":
        article = article.replace('<div id="bid-desk">', bid_form() + "<div>")
    elif rel == "examples/lab/证据实验.md":
        article = evidence_panels(article)
    elif rel == "examples/lab/迁移练习.md":
        article = case_panels(article)
    if rel in {"README.md", "README.en.md", "examples/lab/README.md"}:
        up = "../../" if rel.startswith("examples/") else ""
        label = "Download lab files" if rel == "README.en.md" else "下载独立实验包"
        desc = ("Exercises, data and templates. Includes solutions." if rel == "README.en.md"
                else "含程序、题袋与空表，另有参考答案。首次试做请由保管人单独发卷。")
        link = f'<p class="kit"><a download href="{up}{NAME}">{label} · {REVISION}</a>　{desc}</p>'
        pos = article.index("</h1>") if up else article.index("</h2>", article.index(
            'id="editions-and-downloads"' if rel == "README.en.md" else 'id="下载与版本"'))
        article = article[:pos+5] + link + article[pos+5:]
    return article
