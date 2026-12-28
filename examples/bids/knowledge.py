"""第 18—23 章。输入、提取、核准、发布与服务分别验收。"""
from hashlib import sha256
import re
import json
from collections import Counter

from issue import PACKS, record, raw, HERE
from reading import PAGES, align, blocks, candidates, constrain, histories, json_data, Knowledge, read_sheet
from scan import compare


def inventory():
    keys = PACKS["03"]["originals"]
    assert len(keys) == 28
    print("03 袋文号分组", dict(sorted(Counter(k.split("-")[0] for k in keys).items())))
    for d in ["EV-E", "YS-E", "GD-E", "X1", "TECH"]:
        at, seen, fields = record(d)
        print(d, at, seen, "、".join(fields))
    assert "本标" not in record("GD-E")[2]["批次 09-25"]
    assert "当日仅交付组可见" in raw("EV-E")
    assert "仅准编制与内部审查" in raw("X1")
    assert "尚未取得" in raw("TECH")


def layout():
    from word_sample import sample, read_back
    assert read_back(sample()) == record("Z1")[2]
    native = json_data("native.json")
    for d,doc in native.items():
        assert doc["sha256"] == sha256((PAGES / (d + ".pdf")).read_bytes()).hexdigest()
    cells = json_data("cells.json")
    book, merges = read_sheet()
    assert merges == ["A1:D1", "A9:D9"]
    for r in cells:
        a, b, c, d = r["box"]
        found = [t for t,x,y,w,h in native["LB-B"]["pages"][r["page"]-1]
                 if a < (x+w)/2 < c and b < (y+h)/2 < d]
        label = "ABCD"[r["column"]-1] + str(r["row"]+2)
        assert "".join(found) == book[label] == r["text"], label
    print("PDF 和工作表逐格比对", len(cells), "格。B6", book["B6"])
    for filename, want in [("ocr-block.json", 0), ("ocr.json", 14)]:
        data = json_data(filename)
        for i, page in enumerate(data["pages"], 1):
            assert page["sha256"] == sha256((PAGES / f"LB-B-{i}.png").read_bytes()).hexdigest()
        got = sum(x[-1] for x in compare(data,cells))
        print("固定识别记录，页面模式", data["psm"], got, "/", len(cells))
        assert got == want
    misses = []
    for r, cell in zip(json_data("ocr-cells.json"), cells, strict=True):
        assert r[:3] == [cell["page"],cell["row"],cell["column"]]
        if r[-1] != cell["text"]:
            misses.append((r,cell["text"]))
    print("已知格位分开识别，需回看", misses)
    assert len(cells) == 28 and len(misses) == 2
    for doc,key,text,page,box in blocks():
        assert text == re.sub(r"\s+", "", record(doc)[2][key])
        print(doc, page, key, box)


def extract():
    # 这些计分用的参考项只在候选生成之后参与对照，位置和字段共同确定一个值。
    raw_items = candidates()
    kept, held = constrain(raw_items)
    reference = {
        ("HT-C","第 2 页　第 2.1 条","交付物","建设方案"),
        ("HT-C","第 2 页　第 2.2 条","排除范围","数据治理系统的软件开发、部署和上线实施"),
        ("BC-E","第 1 条　适用范围","补充合同","HT-E"),
        ("BC-E","第 1 条　适用范围","单独立项","否"),
        ("BC-E","第 1 条　适用范围","增补事项","生产设备数据采集及两组接口"),
        ("YS-B","第 2 页　验收结论","终验通过日","2025-08-22"),
        ("YS-B","第 2 页　验收结论","现场负责人","林浩然"),
        ("Z1","S01 附注 1","区间起点","2023-10-01"),
        ("Z1","S01 附注 1","区间终点","2026-09-30"),
    }
    for rows, errors in [(raw_items,3),(kept,0)]:
        baseline = {(x["doc"],x["key"],x["field"],x["value"]) for x in rows}
        assert (len(baseline & reference),len(baseline-reference),len(reference-baseline)) == (8,errors,1)
        print("候选",len(rows),"正确",len(reference & baseline),"误抽",len(baseline-reference),
              "漏抽",sorted(reference-baseline))
    for row, reason in held:
        print("退回",row["doc"], row["quote"], reason)
    assert constrain([dict(kept[0], start=0)])[0] == []


def mappings():
    db = align()
    counts = lambda v: db.execute("""SELECT pid, COUNT(*) FROM links
             WHERE since <= ? AND (until_v IS NULL OR ? < until_v)
             GROUP BY pid ORDER BY pid""",(v,v)).fetchall()
    assert dict(counts(1))["PRJ-2025-036"] == 6
    def reports(v):
        # 先让验收报告认原约，再经当前有效的合同对照找立项。
        db.execute("CREATE TEMP TABLE IF NOT EXISTS findings(contract TEXT PRIMARY KEY, report TEXT, dt TEXT)")
        for row in histories().values():
            if row["report"]:
                db.execute("INSERT OR IGNORE INTO findings VALUES(?,?,?)",
                           (row["contract"],row["report"],row["final"]))
        return db.execute('''SELECT s.id, l.pid, f.report, f.dt FROM sources s
             JOIN links l ON s.id=l.id
             LEFT JOIN findings f ON s.id=f.contract
             WHERE s.id LIKE 'HT-%' AND since<=? AND (until_v IS NULL OR ?<until_v)
             ORDER BY s.id, l.pid''',(v,v)).fetchall()
    one=reports(1)
    assert len(one)==7 and [r[0] for r in one if not r[2]]==["HT-D"]
    assert len({r[1] for r in one})==7
    print("第一版的青源两约", [r for r in one if r[0] in ("HT-C", "HT-D")])
    original = db.execute("SELECT id,content FROM sources ORDER BY id").fetchall()
    db.execute("INSERT INTO links VALUES ('HT-C','PRJ-2025-041',2,NULL,'练习误接')")
    q = """SELECT id, count(DISTINCT pid) FROM links
           WHERE since<=? AND (until_v IS NULL OR ?<until_v) GROUP BY id HAVING count(DISTINCT pid)>1"""
    collisions = db.execute(q, (2,2)).fetchall()
    assert collisions == [("HT-C",2)]
    two=reports(2)
    extra=("HT-C","PRJ-2025-041","YS-C","2025-06-20")
    assert set(two)-set(one)=={extra} and len(two)==8
    print("第二版多出",extra)
    db.execute("UPDATE links SET until_v=3 WHERE id='HT-C' AND since=2")
    assert db.execute(q,(2,2)).fetchall() == collisions and not db.execute(q,(3,3)).fetchall()
    assert reports(3)==one and reports(2)==two
    assert counts(1)==counts(3) and counts(1)!=counts(2)
    assert original == db.execute("SELECT id,content FROM sources ORDER BY id").fetchall()
    print("原始行",len(original),"启衡五个名称来源及合同",dict(counts(1))["PRJ-2025-036"])
    print("第二版冲突",collisions,"第三版已撤，按第二版仍能重放。")
    db.close()


def publication():
    # 追加式历史演练。26 日对照撤回只在副本里发生。
    events = [(20,"会议结论","EV-E"),(23,"正式签署","YS-E"),(25,"档案收件","GD-E"),
              (25,"准许内部编制","X1"),(26,"模拟撤回用途","撤回单")]
    def view(day):
        active = {k:d for dt,k,d in events if dt<=day}
        fact = "YS-E" if "正式签署" in active else active.get("会议结论")
        archive = "档案收件" in active and fact=="YS-E"
        allow = archive and "准许内部编制" in active and "模拟撤回用途" not in active
        return fact,archive,allow
    assert [(record(x)[1][-2:]) for _,_,x in events[:-1]] == ["20","23","25","25"]
    assert view(25)==("YS-E",True,True) and view(26)==("YS-E",True,False)
    print("观察日　依据　正式档案可取　本次用途获准")
    for day in (21,24,25,26,25):
        print(day, *view(day))


def service():
    svc = Knowledge()
    def ask(who,role):
        return svc.query(who,role,"Z1","内部编制","2026-09-27")
    for who, role in [("档案员","档案"),("陈志远","经理"),("合作人","外部")]:
        print(who,ask(who,role))
    assert ask("合作人","外部")=={"state":"不在请求范围"}
    assert "location" not in ask("陈志远","经理")
    assert ask("周晓彤","档案")=={"state":"身份不符"}
    assert ask("周晓彤","商务")["source"]=="YS-E"
    probe=ask("周晓彤","商务")
    probe["source"]="改错"
    assert ask("周晓彤","商务")["source"]=="YS-E"
    assert svc.query("周晓彤","商务","Z1","向外递交","2026-09-27")=={"state":"不在请求范围"}
    for day in ["2026-09-24", "2026-09-30", "2026-09-99"]:
        assert "source" not in svc.query("周晓彤","商务","Z1","内部编制",day)
    assert "project" not in svc.query("周晓彤","商务","Z2","内部编制","2026-09-27")
    svc.withdraw("YS-E")
    assert "source" not in ask("周晓彤","商务")
    assert ask("档案员","档案")["source"]=="YS-E"
    svc.data_epoch += 1
    assert ask("陈志远","经理")=={"state":"索引待更新"}
    svc.index_epoch = svc.data_epoch
    assert ask("陈志远","经理")["epoch"]==2
    # 交卷后才取第 17 章存档。按跨篇相同字段比对，不把分类或任职以外的列写成已复核。
    # 打开封存参考之前，先从合同与状态原件计算 03 袋截止时点的答卷。
    answers=[]
    for c,p in sorted(svc.store.items()):
        report=p["report"]
        if p["vendor"]!="澄川数字技术有限公司":
            reason="非投标主体"
        elif p["kind"] not in ("综合","独立"):
            reason="未承接建设"
        elif not report:
            signed=record("ZT-D1")[2]["签认"]
            reason=signed if c+" 仍处于试运行，未组织最终验收" in signed else "待查终验"
        else:
            reason="满足初筛" if "2023-10-01"<=p["final"]<="2026-09-30" else "区间外"
        status={"满足初筛":"候选","待查终验":"待核"}.get(reason,"排除")
        answers.append([c[3:],status,reason,report])
    from rdflib import Graph, Namespace
    g = Graph().parse(HERE / "graph" / "z1.ttl", format="turtle")
    b = Namespace("https://example.org/bid/")
    refs = {}
    for r in g.query("""PREFIX b: <https://example.org/bid/>
      SELECT ?c ?p ?t ?client ?company ?kind ?report ?day WHERE {
        ?c b:project ?p ; b:buyer ?client ; b:vendor ?company .
        ?p b:category ?kind ; b:title ?t .
        OPTIONAL { ?report b:basedOn ?c ; b:records/b:passedOn ?day }
      }"""):
        c,p,t,buyer,provider,kind,rep,day = [str(v).removeprefix(str(b)) if v else None for v in r]
        assert c not in refs
        refs[c] = dict(pid=p,contract=c,title=t,buyer=buyer,vendor=provider,kind=kind,report=rep,final=day)
    from formal import query
    assert answers == query(g,4) == json.loads((HERE/"graph"/"expected.json").read_text(encoding="utf-8"))["4"]
    print("按原件重做第 4 问，与封存答案相同", [r[0] for r in answers if r[1]=="候选"])
    assert svc.store == refs and len(refs)==7
    print("七份合同各八栏相符，含 D 的两处无值。另核任职和响应须重跑相应题。")


def run(n):
    [inventory,layout,extract,mappings,publication,service][n-18]()
