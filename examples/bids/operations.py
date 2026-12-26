"""第六篇的操作与管理题。可重复的本地数据，不访问任何企业或厂商系统。"""
from fractions import Fraction
from copy import deepcopy

from issue import record
from score import audit, read_draft, candidates, projects


def layers():
    baseline={f"V{i}":audit(read_draft("Z1-V"+str(i))) for i in (1,2,3)}
    assert [r["total"] for r in baseline.values()]==[6,4,6]

    def inspect(when,read_from,cite,points):
        required="V3" if when=="当前" else when
        defects=[]
        if required!=read_from:
            defects.append("读取范围错")
        if points!=baseline[read_from]["total"]:
            defects.append("计算错")
        if read_from!=cite:
            defects.append("引用错")
        print(when,read_from,cite,points,defects or "相符")
        return defects
    assert inspect("当前","V3","V1",6)==["引用错"]
    assert inspect("当前","V1","V1",6)==["读取范围错"]
    assert inspect("V2","V2","V2",4)==[]
    assert inspect("当前","V3","V3",4)==["计算错"]
    assert inspect("当前","V3","V3",6)==[]
    for rows_per_s in [100,50]:
        print(rows_per_s,"行每秒，完整就绪",4+600//rows_per_s+2+3+1,"秒")


def integrate():
    from actions import Target,propose,digest
    proposal=propose()
    t=Target()
    try:
        seen={}
        t.authorize(proposal)
        assert t.status(proposal) is None and not t.count()
        print("已确认，练习稿",t.count(),"本地登记",len(seen))
        try:
            t.execute(proposal,timeout=True)
        except TimeoutError:
            print("调用端未知。旁观者检查目标",t.count(),"本地登记",len(seen))
        def sync(req,reply):
            if req!=proposal.key or reply!=t.status(proposal) or reply is None:
                return "隔离"
            body=t.reread(proposal,reply)
            if req in seen:
                if seen[req]!=(reply,digest(body)):
                    return "隔离"
                return "已有相同记录"
            seen[req]=(reply,digest(body))
            return "补登记"
        receipt=t.status(proposal)
        assert receipt and t.count()==1 and len(seen)==0
        assert sync("别次委托",receipt)=="隔离"
        assert sync(proposal.key,("Z1-V3",receipt[1]))=="隔离"
        assert len(seen)==0
        assert sync(proposal.key,receipt)=="补登记"
        assert sync(proposal.key,receipt)=="已有相同记录"
        assert len(seen)==t.count()==1
        print("错号隔离。取回",receipt[0],"目标",t.count(),"登记",len(seen),"迟到回执不重复登记")
    finally:
        t.close()


def migrate():
    # 在一份隔离的历史副本上，把过粗的“完成”解释改成三个状态。
    base=projects()
    rows=[("B","完成","YS-B"),("E","完成","YS-E"),("D","完成",None)]
    def serve(v,since):
        seen=rows[:since]
        current={}
        for k,old,doc in seen:
            kind="待核"
            if doc:
                fields=record(doc)[2]
                if base[k]["id"] not in fields["登记"]:
                    raise ValueError("对象错")
                if "最终验收通过" in fields.get("第 2 页　验收结论",""):
                    kind="最终"
                elif "仅通过第一阶段" in fields.get("结论",""):
                    kind="阶段"
            # 旧消费者不认识阶段。兼容视图不给它“完成”，另留需查的记录。
            if v=="兼容视图":
                kind="完成" if kind=="最终" else "待核"
            current[k]=kind
        accepted=sorted(k for k,value in current.items() if value in {"最终","完成"})
        return accepted, current["D"]
    print("若一律映成终验",sorted(k for k,s,d in rows if s=="完成"))
    first=serve("细分",3)
    assert first==(["B","E"],"待核")
    history=deepcopy(rows)
    print("初次迁移",first)
    rows.append(("D","完成","JD-D"))
    new=serve("细分",4)
    back=serve("兼容视图",4)
    print("新增后",new,"回退后",back)
    assert new==(["B","E"],"阶段") and back==first
    assert rows[:3]==history and rows[3][2]=="JD-D" and serve("细分",3)==first
    assert serve("细分",4)==new and candidates("Z1",data=base)=={"A":["YS-A"],"B":["YS-B"],"E":["YS-E"]}
    print("新增的阶段记录仍在。重启细分",serve("细分",4),"教育标历史未改。")


def service_cost():
    for n in (9,12,20,30,45):
        free=Fraction((210-80)*n,60)
        net=free-20
        months=900/net if net>0 else None
        print(n, "每月腾出",str(free),"扣维护后",str(net),
              "人时平衡月数",str(months) if months else "不平衡")
        if n==30:
            assert (free,net,months)==(65,45,20)
    # 旧稿服务台的两本独立教学账由随书 POC 入口另外复算。
    assert 2000*(3-1)*120//60==8000 and 8000*12-3500*12-24000==30000


def transfer():
    # 不连接设备。只问能否出示对应单据，绝不发出任何操作指令。
    desk=[("维修单","M1","关闭"),("复测记录","M2","通过"),("使用决定","M1","待核")]
    def query(rows):
        return tuple((kind,"M1",val) in rows for kind,val in
                     [("维修单","关闭"),("复测记录","通过"),("使用决定","签认")])
    results=[query(desk)]
    desk.append(("复测记录","M1","通过"))
    results.append(query(desk))
    desk[-2]=("使用决定","M1","签认")
    results.append(query(desk))
    assert results==[(True,False,False),(True,True,False),(True,True,True)]
    print("三项登记",results)
    import json
    from issue import HERE
    archive=json.loads((HERE/"z1-archive.json").read_text(encoding="utf-8"))
    assert [audit(read_draft(x))["total"] for x in archive["baseline"]]==archive["totals"]
    assert archive["review"]["R1"] in record("R1")[2]["结果"]
    assert not archive["authority"]
    print("封存",archive["baseline"],archive["totals"],archive["review"],"跨标授权",archive["authority"])


def run(n):
    {30:layers,32:integrate,33:migrate,34:service_cost,35:transfer}[n]()
