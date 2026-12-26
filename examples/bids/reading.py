"""课堂资料读入。抽取阶段只见给定摘录，不读取参考答案或第三篇的登记图。"""
from pathlib import Path
import json
import re
import sqlite3
from collections import defaultdict
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from issue import PACKS, HERE, record, raw

PAGES = HERE / "pages"


def json_data(name):
    return json.loads((PAGES / name).read_text(encoding="utf-8"))


def read_sheet():
    """只实现 LB-B 练习工作表实际使用的内联字符串和数值。"""
    with ZipFile(PAGES / "LB-B.xlsx") as archive:
        doc = ET.fromstring(archive.read("xl/worksheets/sheet1.xml"))
    cells = {}
    for cell in doc.findall(".//{*}c"):
        cells[cell.attrib["r"]] = "".join(cell.itertext())
    merges = [e.attrib["ref"] for e in doc.findall(".//{*}mergeCell")]
    return cells, merges


def section_text(doc, page):
    return "".join(w[0] for w in json_data("native.json")[doc]["pages"][page-1])


def lines_for(doc, page, key):
    """用原生页上的标题与下一标题定位。本练习只处理相邻且不重名的小节。"""
    words = json_data("native.json")[doc]["pages"][page-1]
    words = sorted(words, key=lambda w: (round(w[2], 1), w[1]))
    body = "".join(t[0] for t in words)
    anchor = re.sub(r"\s+", "", key)
    pos = body.index(anchor) + len(anchor)
    ends = [body.find(re.sub(r"\s+", "", title), pos) for title in record(doc)[2]]
    ends += [body.find("合成页", pos)]
    end = min(k for k in ends if k >= 0)
    result = []
    index = 0
    for t in words:
        if pos <= index < end:
            result.append(t)
        index += len(t[0])
    assert result
    return result


def blocks():
    for doc, page, key in [
        ("HT-C", 2, "第 2 页　第 2.1 条"),
        ("HT-C", 2, "第 2 页　第 2.2 条"),
        ("BC-E", 1, "第 1 条　适用范围"),
        ("YS-B", 2, "第 2 页　验收结论"),
        ("Z1", 2, "S01 附注 1"),
    ]:
        tokens = lines_for(doc, page, key)
        text = "".join(x[0] for x in tokens)
        box = [min(x[1] for x in tokens), min(x[2] for x in tokens),
               max(x[3] for x in tokens), max(x[4] for x in tokens)]
        yield doc, key, text, page, box


def candidates():
    """固定规则产生未经审核的词面候选。每一项都带有原文位置。"""
    out = []
    for doc, section, text, page, box in blocks():
        def emit(field, value, quoted):
            i = text.index(quoted)
            out.append(dict(doc=doc, version=1, key=section, page=page, box=box,
                            start=i, end=i+len(quoted), quote=quoted, field=field, value=value))
        if "建设方案" in text:
            emit("交付物", "建设方案", "建设方案")
            emit("实施", "建设", "建设方案")
        if match := re.search(r"不包含(.+?)。", text):
            emit("实施", "建设", match[0])
            emit("排除范围", match[1], match[0])
        if match := re.search(r"补充(HT-\w+)，", text):
            emit("补充合同", match[1], match[0])
            emit("单独立项", "是", "单独立项")
            if "不单独立项" in text:
                emit("单独立项", "否", "不单独立项")
        if match := re.search(r"于(\d{4}-\d\d-\d\d)最终验收通过", text):
            emit("终验通过日", match[1], match[0])
        if match := re.search(r"负责人为(.+?)。", text):
            emit("现场负责人", match[1], match[0])
        if match := re.search(r"(\d{4}-\d\d-\d\d)至(\d{4}-\d\d-\d\d)两端含", text):
            emit("区间起点", match[1], match[0])
            emit("区间终点", match[2], match[0])
    return out


def constrain(items):
    """仅本题目标词表。保留未通过项及理由，禁止把被排除内容转为肯定实施。"""
    allowed = {
        "HT": {"交付物", "实施", "排除范围"},
        "BC": {"补充合同", "单独立项", "增补事项"},
        "YS": {"现场负责人", "终验通过日"},
        "Z1": {"区间起点", "区间终点"},
    }
    kept, held = [], []
    sections = {(d, k): s for d,k,s,_,_ in blocks()}
    for row in items:
        text = sections[(row["doc"], row["key"])]
        reason = None
        if text[row["start"]:row["end"]] != row["quote"]:
            reason = "位置不符"
        elif row["field"] not in allowed.get(row["doc"].split("-")[0], set()):
            reason = "文件范围不符"
        elif row["field"] == "实施" and ("不包含" in row["quote"] or "方案" in row["quote"]):
            reason = "否定范围或方案成果不能证明实施"
        elif row["field"] == "单独立项" and "不单独立项" in text and row["value"] == "是":
            reason = "与条款的否定范围相反"
        if reason:
            held.append((row, reason))
        else:
            kept.append(row)
    return kept, held


def histories():
    """从 03 袋恢复七项历史，不把同一客户当作同一履约。后续用途决定不在这里。"""
    contracts, reports = {}, {}
    for doc in PACKS["03"]["originals"]:
        fields = record(doc)[2]
        if doc.startswith("HT-"):
            p, title, buyer, provider = re.fullmatch(
                r"项目 (\S+)　(.+?)。委托方为(.+?)，承接方为(.+?)。", fields["登记"]).groups()
            section = fields["第 2 页　第 2.1 条"]
            if "方案" in section and "不包含" in fields["第 2 页　第 2.2 条"]:
                kind = "咨询"
            elif "数据治理" not in section:
                kind = "其他"
            elif "六个子系统" in section or "五个系统" in section:
                kind = "综合"
            else:
                kind = "独立"
            contracts[doc] = dict(pid=p, contract=doc, title=title, buyer=buyer, vendor=provider, kind=kind,
                                  report=None, final=None)
        if doc.startswith("YS-"):
            contract = re.search(r"依据合同 (HT-\w+)", fields["第 1 页　验收对象"])[1]
            if contract in reports:
                raise ValueError("同合同出现多份报告，转复核")
            reports[contract] = (doc, re.search(r"于 (\S+) 最终验收通过", fields["第 2 页　验收结论"])[1])
    for k, (doc, day) in reports.items():
        p = contracts[k]
        info = record(doc)[2]["登记"]
        if not all(x in info for x in (p["pid"], p["buyer"], p["vendor"])):
            raise ValueError("主体或立项冲突")
        p.update(report=doc, final=day)
    return contracts


def align():
    """单独保存源行和有起止版的对照，不改写原始记录。"""
    db = sqlite3.connect(":memory:")
    db.executescript("""
    CREATE TABLE sources(id TEXT PRIMARY KEY, content TEXT NOT NULL);
    CREATE TABLE links(id TEXT, pid TEXT, since INTEGER, until_v INTEGER, reason TEXT,
                       PRIMARY KEY(id, pid, since));
    """)
    fields = record("MAP-E")[2]
    for src, value in fields.items():
        if src == "登记":
            continue
        db.execute("INSERT INTO sources VALUES(?, ?)", (src, value))
        db.execute("INSERT INTO links VALUES(?,?,1,NULL,?)",
                   (src, re.search(r"项目 (\S+)", fields["登记"])[1], "MAP-E 交付与档案复核"))
    for cid, p in histories().items():
        db.execute("INSERT INTO sources VALUES (?,?)", (cid, raw(cid)))
        db.execute("INSERT INTO links VALUES(?,?,1,NULL,?)", (cid,p["pid"],"各合同登记"))
    db.commit()
    return db


class Knowledge:
    """只读接口实验。岗位可见字段为教学设定，不连接外部知识库。"""
    def __init__(self):
        self.store = histories()
        self.cache = {}
        self.index_epoch = self.data_epoch = 1
        self.policy_epoch = 1
        self.revoked = set()

    def withdraw(self, code):
        self.revoked.add(code)
        self.policy_epoch += 1

    def query(self, user, role, package, purpose, at, code="HT-E"):
        # 这里模拟已经核验的调用人。参数来自调用上下文，不能由提示词改写。
        keys = {"档案员": "档案", "陈志远": "经理", "合作人": "外部", "周晓彤": "商务"}
        if keys.get(user) != role or user not in keys:
            return {"state": "身份不符"}
        from datetime import date
        try:
            if date.fromisoformat(at).isoformat() != at:
                raise ValueError
        except (TypeError, ValueError):
            return {"state": "日期格式不符"}
        ident = user, role, package, purpose, at, code, self.policy_epoch, self.data_epoch, self.index_epoch
        if ident in self.cache:
            return dict(self.cache[ident])
        if role == "外部" or code != "HT-E" or package != "Z1" or purpose != "内部编制":
            result = {"state": "不在请求范围"}
        elif self.index_epoch != self.data_epoch:
            result = {"state": "索引待更新"}
        elif at < "2026-09-25" or at >= "2026-09-30":
            # 这里按日终。截止日 12 点不能用当天日终代替。
            result = {"state": "不在本次日终范围"}
        else:
            p = self.store[code]
            result = {"state": "可核历史", "project": p["pid"], "passed": p["final"],
                      "epoch": self.data_epoch}
            if role == "档案":
                result.update(source=p["report"], location="GD-E/09-25", version=1)
            if role in ("商务", "经理"):
                ok = p["report"] not in self.revoked and p["report"] in record("X1")[2]["批准的材料清单"]
                result.update(selection="可由受托商务编制" if ok else "用途已撤")
                if role == "商务" and ok:
                    result.update(source=p["report"], version=1, grant="X1")
        self.cache[ident] = dict(result)
        return result
