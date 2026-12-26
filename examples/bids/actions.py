"""受托修改的本地演练。所有写入均限在新建的 SQLite 练习库里。"""
from dataclasses import asdict, dataclass, replace
from datetime import datetime
from hashlib import sha256
import json
import sqlite3

from issue import record
from reading import Knowledge
from score import audit, read_draft


def encode(o):
    return json.dumps(o,ensure_ascii=False,sort_keys=True,separators=(",",":"))


def digest(fields):
    return sha256(encode(fields).encode("utf-8")).hexdigest()


@dataclass(frozen=True)
class Proposal:
    key: str
    operator: str
    package: str
    base: str
    baseline: str
    action: str
    page: str
    source: str
    version: int
    purpose: str
    expires: str


def propose():
    fields=record("Z1-V2")[2]
    assert "SM-B2，来源 YS-B" in fields["第 21 页"]
    return Proposal("练-01","周晓彤","Z1","Z1-V2",digest(fields),"另建工作稿",
                    "第 21 页","YS-E",1,"内部编制","2026-09-29T09:00+08:00")


def controlled_copy():
    f=record("YS-E")[2]
    assert "签署状态齐全" in f["第 2 页　签署栏"]
    return "YS-E，来源 YS-E。"+ "".join(f[h] for h in (
        "登记","第 1 页　验收对象","第 2 页　验收结论"))+"签署页齐全。"


class Target:
    def __init__(self):
        self.db=sqlite3.connect(":memory:")
        self.db.executescript("""
        CREATE TABLE work(req TEXT PRIMARY KEY, params TEXT NOT NULL,
                 name TEXT UNIQUE, body TEXT NOT NULL, content_id TEXT NOT NULL);
        CREATE TABLE base(name TEXT PRIMARY KEY, body TEXT NOT NULL);
        """)
        self.db.execute("INSERT INTO base VALUES (?,?)",("Z1-V2",encode(record("Z1-V2")[2])))
        self.db.commit()
        self.approved=None
        self.identity="周晓彤"  # 模拟登录上下文
        self.access=Knowledge()
        self.at="2026-09-28T16:00+08:00"
        self.log=[]

    def count(self):
        return self.db.execute("SELECT COUNT(*) FROM work").fetchone()[0]

    def authorize(self,p):
        terms=record("J1")[2]["授权范围"]
        assert "陈志远委托周晓彤基于 Z1-V2 更正第 3 行附件" in terms
        assert "教育标工作副本" in terms and "第 21 页" in record("J1")[2]["复核意见"]
        # 教学追加。J1 给人，不能自动转交给软件。此处模拟经办人在场签认本次参数。
        if p!=propose() or p.operator!=self.identity:
            raise PermissionError("超出本次提议")
        self.approved=encode(asdict(p))
        self.log.append(("确认",p.key,p.operator,p.base,p.page,p.expires))

    def guard(self,p):
        if self.approved!=encode(asdict(p)) or p.operator!=self.identity:
            raise PermissionError("无匹配确认")
        now=datetime.fromisoformat(self.at)
        if now>=datetime.fromisoformat(p.expires) or now<datetime.fromisoformat("2026-09-28T16:00+08:00"):
            raise PermissionError("练习确认已失效")
        visible=self.access.query(self.identity,"商务",p.package,p.purpose,now.date().isoformat())
        if (visible.get("source"),visible.get("version"))!=(p.source,p.version):
            raise PermissionError("缺少用途许可")
        seen=self.db.execute("SELECT body FROM base WHERE name=?",(p.base,)).fetchone()
        if not seen or digest(json.loads(seen[0]))!=p.baseline:
            raise PermissionError("基准已变")
        return json.loads(seen[0])

    def status(self,p):
        self.guard(p)
        return self.db.execute("SELECT name,content_id FROM work WHERE req=? AND params=?",
                               (p.key,encode(asdict(p)))).fetchone()

    def execute(self,p,timeout=False,fail_before=False):
        # 此练习只有一个连接，明确把比对、写入和回执放在一起。
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            body=self.guard(p)
            prior=self.status(p)
            if prior:
                self.log.append(("复用回执",prior[0]))
                return prior
            if self.db.execute("SELECT 1 FROM work WHERE req=?",(p.key,)).fetchone():
                raise PermissionError("请求号已用于其他参数")
            body[p.page]=controlled_copy()
            name="Z1-练习副本-01"
            receipt=(name,digest(body))
            self.db.execute("INSERT INTO work VALUES(?,?,?,?,?)",
                            (p.key,encode(asdict(p)),name,encode(body),receipt[1]))
            if fail_before:
                raise RuntimeError("提交前模拟失败")
        self.log.append(("目标已提交",name,receipt[1]))
        if timeout:
            raise TimeoutError("提交后丢失应答")
        return receipt

    def reread(self,p,receipt):
        original=self.guard(p)
        assert self.status(p)==receipt
        raw=self.db.execute("SELECT body FROM work WHERE name=?",(receipt[0],)).fetchone()[0]
        result=json.loads(raw)
        if digest(result)!=receipt[1]:
            raise ValueError("重读内容与回执不符")
        changes={k for k in result.keys() | original.keys() if original.get(k)!=result.get(k)}
        if changes!={"第 21 页"} or result[p.page]!=controlled_copy():
            raise ValueError("差异超出范围")
        checked=audit(read_draft(receipt[0],result))
        assert checked["projects"]==["A","B","E"]
        self.log.append(("重读",p.page,checked["rows"][-1]["reason"],checked["total"]))
        return result

    def close(self):
        self.db.close()


def trial(n):
    p=propose()
    print("提议",asdict(p))
    if n==28:
        for kind in ("只读","提案","改页","换人","超时限","撤用途","换稿","已确认"):
            t=Target()
            try:
                if kind not in ("只读","提案"):
                    t.authorize(p)
                if kind=="换人":
                    t.identity="陈志远"
                elif kind=="超时限":
                    t.at=p.expires
                elif kind=="撤用途":
                    t.access.withdraw("YS-E")
                elif kind=="换稿":
                    v=record(p.base)[2]
                    v["扉页"]+="（另行修订）"
                    t.db.execute("UPDATE base SET body=?",(encode(v),))
                    t.db.commit()
                try:
                    if kind=="只读":
                        print("只读，未调用修改")
                    else:
                        got=t.execute(replace(p,page="第 16 页") if kind=="改页" else p)
                        assert kind=="已确认" and t.reread(p,got)
                        print(kind,got[0])
                except PermissionError as e:
                    print(kind,str(e))
                    assert kind not in ("已确认","只读")
                assert t.count()==int(kind=="已确认")
            finally:
                t.close()
        return
    t=Target()
    try:
        try:
            t.execute(p)
        except PermissionError as exc:
            print("拒绝",str(exc),t.count())
        assert t.count()==0
        t.authorize(p)
        try:
            t.execute(p,fail_before=True)
        except RuntimeError:
            print("提交前失败，受控回滚",t.count())
        assert t.count()==0 and t.status(p) is None
        try:
            t.execute(p,timeout=True)
        except TimeoutError:
            t.log.append(("客户端未获应答",p.key,"未知"))
        receipt=t.status(p)
        assert receipt and t.count()==1
        t.log.append(("回查",*receipt))
        assert t.execute(p)==receipt and t.count()==1
        result=t.reread(p,receipt)
        assert digest(record(p.base)[2])==p.baseline
        print(*t.log,sep="\n")
        print(result[p.page])
        print("生成",t.count(),"份。仅本地副本。待独立复核。")
        # 另在本练习库污染保存的副本，确认不会把旧回执充当重读。
        result[p.page]=record(p.base)[2][p.page]
        t.db.execute("UPDATE work SET body=?",(encode(result),))
        t.db.commit()
        try:
            t.reread(p,receipt)
        except ValueError as exc:
            print("模拟换回旧页",str(exc))
        else:
            raise AssertionError("未挡住旧页")
    finally:
        t.close()
