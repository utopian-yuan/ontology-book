"""第 24—29 章。固定请求、引文与离线检索对照。没有向外部模型发送材料。"""
from copy import deepcopy
import json
from math import sqrt
import re

from issue import HERE, raw, record
from score import read_draft, projects, audit, candidates


def ask(request):
    # 自然语言步骤由读者在纸上完成。这里只解读受限委托，不执行自由输入的查询。
    if request.keys() != {"意图", "标包", "关系", "时点", "范围"}:
        return "请补齐请求或去除多余选项", []
    if request["关系"] not in ("所依据的合同",):
        return "关系未定义", []
    if request["意图"] != "历史初筛":
        return "请明确要交原文、名单还是逐页复核", []
    if (request["标包"], request["时点"], request["范围"]) != (
            "Z1", "2026-09-30T12:00+08:00", "内审03"):
        return "没有这一组受托查询", []
    from formal import query, load
    return "q4", query(load("z1"), 4)


def understanding():
    request = {"意图":"历史初筛", "标包":"Z1", "关系":"所依据的合同",
               "时点":"2026-09-30T12:00+08:00", "范围":"内审03"}
    for k,v in [("意图","做过"),("关系","属于本次合格业绩"),("标包","Z2")]:
        state, hits = ask({**request,k:v})
        print(v,state)
        assert not hits and state!="q4"
    plan, hits = ask(request)
    assert plan=="q4" and len(hits)==7
    assert [h[0] for h in hits if h[1]=="候选"]==["A","B","E"]
    correct = json.loads((HERE/"graph"/"expected.json").read_text(encoding="utf-8"))["4"]
    assert hits==correct
    print("重放第 14 章",plan,len(hits),"行，逐列差异",len([a for a,b in zip(hits,correct) if a!=b]))
    for row in hits:
        print(*row)


# 每条引文指到一个或多个原文位置。先查读取权限，本题假定内审员有权读下列合成件。
LOC = {
    "会": ("EV-E", ("第 4 项",)),
    "验": ("YS-E", ("第 1 页　验收对象","第 2 页　验收结论","第 2 页　签署栏")),
    "档": ("GD-E", ("批次 09-25",)),
    "批": ("X1", ("批准范围","限制","批准的材料清单")),
    "约": ("HT-E", ("第 2 页　第 2.1 条",)),
}
QUESTIONS = {
    "通过": ("验", ("依据合同 HT-E", "2026-09-20 最终验收通过", "2026-09-23")),
    "归档": ("档", ("YS-E", "签署版 1", "收件与版本")),
    "编制": ("批", ("小周", "教育标本包", "YS-E", "仅准编制与内部审查")),
}


def piece(key, date="2026-09-27"):
    if key not in LOC:
        return ""
    d, headers = LOC[key]
    _,seen,s = record(d)
    if seen>date:
        return ""
    return "\n".join(s[h] for h in headers)


def review(bundle, answer, date="2026-09-27"):
    """本题预先写好的原子主张与可接受证据表，无通用自然语言蕴含能力。"""
    slots={k:piece(k,date) for k in bundle if piece(k,date)}
    relevant={row[0] for row in QUESTIONS.values()}
    opened,supported=0,0
    assert len(answer)==len(QUESTIONS)
    for claim,ref in answer:
        if ref in slots:
            opened+=1
            if claim in QUESTIONS:
                key,terms=QUESTIONS[claim]
                supported+=int(ref==key and all(t in slots[ref] for t in terms))
    return len(relevant & slots.keys()),opened,supported


def grounded():
    cards = [("通过","验"),("归档","档"),("编制","批")]
    runs=[("原题","验档批",cards,(3,3,3)),
          ("只换材料","验会批",cards,(2,2,2)),
          ("另指会记","验会批",[cards[0],("归档","会"),cards[2]],(2,3,2)),
          ("只换答句","验档批",cards[:2]+[("递交","批")],(3,3,2)),
          ("只换引文","验档批",cards[:2]+[("编制","验")],(3,3,2))]
    for name,files,sentences,expected in runs:
        marks=review(files,sentences)
        print(name,marks,"三列分别除以 3")
        assert marks==expected
    assert review("验档批",cards,"2026-09-24")== (1,1,1)
    for label,ref in cards:
        print(label,LOC[ref])


# 同一批内审核读的摘录。仅用摘录正文计分，末尾文号用于稳定破同分。
CORPUS={
    "B1":("HT-B","第 2 页　第 2.1 条"),
    "B2":("LB-B","第 2 页　续表"),
    "B3":("YS-B","第 1 页　验收对象"),
    "B4":("YS-B","第 2 页　验收结论"),
    "G1":("HT-G","第 2 页　第 2.1 条"),
    "G2":("YS-G","第 1 页　验收对象"),
    "G3":("YS-G","第 2 页　验收结论"),
    "A1":("YS-A","第 1 页　验收对象"),
    "E1":("HT-E","第 2 页　第 2.1 条"),
    "E2":("YS-E","第 2 页　验收结论"),
    "C1":("HT-C","第 2 页　第 2.2 条"),
}
TERMS=("数据治理","子系统","验收","通过","第 4 项","智慧校园")
AXES=(("数据治理","主数据","数据标准"),("子系统","系统","平台"),
      ("验收","测试","校核"),("通过","完成","交付"),("第 4 项","4 数据"),("智慧校园","云河学院"))


def rank_chunks(drop=False,reverse_tie=False):
    text={k:record(d)[2][h] for k,(d,h) in CORPUS.items()}
    lexical = {k:sum(t in v for t in TERMS) for k,v in text.items()}
    # 六维公开的词组特征。查询向量六个分量都为 1。没有学习权重。
    vectors={k:tuple(int(any(t in v for t in group)) for group in AXES) for k,v in text.items()}
    cos={k:sum(a)/(sqrt(6)*sqrt(sum(x*x for x in a))) if sum(a) else 0.0 for k,a in vectors.items()}
    def best(scores):
        return sorted(sorted(scores, reverse=reverse_tie),key=lambda k:-scores[k])
    # 明确给出合同锚点，禁止沿共同客户扩展。本例关系由人工对照原件后登记。
    edge=[("B1","合同附件","B2"),("B1","报告依据","B3"),("B3","同版结论","B4"),
          ("B1","共同客户","G1"),("G1","报告依据","G2"),("G2","同版结论","G3")]
    assert "HT-B" in record("LB-B")[2]["第 2 页　说明"]
    assert "依据合同 HT-B" in text["B3"]
    if drop:
        edge.remove(("B1","报告依据","B3"))
    queue=["B1"]
    for a in queue:
        for src,rel,dst in edge:
            if a==src and rel in {"合同附件","报告依据","同版结论"} and dst not in queue:
                queue.append(dst)
    # 混合方法先核路径，再按文字与向量名次倒数之和排序，不用参考答案补位。
    le,vec=best(lexical),best(cos)
    combined=best({k:1/(le.index(k)+1)+1/(vec.index(k)+1) for k in queue})
    return {"关键词":le[:4],"词组向量":vec[:4],"图":queue[:4],"混合":combined[:4]},lexical,vectors


def retrieval():
    found,lo,ve=rank_chunks()
    for key in sorted(CORPUS):
        print(key,lo[key],"".join(map(str,ve[key])))
    gold=set("B"+str(i) for i in range(1,5))
    for method,rank in found.items():
        print(method,rank,"命中",len(gold & set(rank)),"/ 4")
        assert len(rank)<=4
    assert set(found["图"])==set(found["混合"])==gold
    print("只倒转并列顺序",rank_chunks(reverse_tie=True)[0])
    assert found["关键词"]==["B3","B1","B2","B4"] and found["词组向量"]==["B3","B2","A1","B1"]
    assert found["混合"]==["B3","B2","B1","B4"]
    reduced=rank_chunks(drop=True)[0]
    assert set(reduced["图"])==set(reduced["混合"])=={"B1","B2"}
    assert reduced["关键词"]==found["关键词"]
    print("撤去报告依据",reduced["图"],reduced["混合"])


def reasoning():
    data=projects()
    strict=deepcopy(data)
    original=read_draft("Z1-V3")
    baseline=audit(original,facts=data)
    for p in strict.values():
        if p["kind"]=="综合":
            p["kind"]="假设排除综合"
    counter=audit(original,facts=strict)
    print("原条款",baseline["projects"],baseline["total"])
    print("仅独立平台",counter["projects"],counter["total"])
    assert (baseline["total"],counter["total"])==(6,2)
    assert candidates("Z1",data=data)=={"A":["YS-A"],"B":["YS-B"],"E":["YS-E"]}
    assert candidates("Z1",data=strict)=={"A":["YS-A"]}
    assert audit(original)==baseline
    wrong=read_draft("Z1-V2")
    assert audit(wrong)["projects"]==["A","B"]
    print("另查未改的 V2",audit(wrong)["rows"][-1])


def run(n):
    if n in (28,29):
        from actions import trial
        trial(n)
    else:
        [understanding,grounded,retrieval,reasoning][n-24]()
