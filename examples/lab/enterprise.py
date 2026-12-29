"""Independent Volume 02 exercises. The guide only reads prompts, never solutions."""

PROMPTS = {
    "delay": "两项交付分别已经验收和还没到期，能合起来算延期吗？",
    "delivery": "更正已经提交，通知已排队。哪种回执能证明许老师的收件系统已接收？",
    "pump": "清单有 P-101，图中缺少类型。校验通过能证明流量已填吗？",
    "correction": "一份原件写 10 m³/h，另一份写 10 L/s。显示为 m³/h 时该如何更正和核准？",
    "alias": "两张卡都写东区主泵。只有一张填了查不到的 P-107，能按相同别名处理吗？",
    "device": "甲是关键设备，乙报高温。升级规则要求两项同时成立，应给谁升级？",
    "scope": "流量和扬程旁只写一处 ±5%，偏差该填在哪一栏？",
    "batch": "41 到 43 号记录中只收到两端，最新时刻能证明已经收齐吗？",
    "timeout": "创建超时，按请求号查到了任务，还要核对什么才能证明已经分派？",
    "ontime": "100 项中 80 项按时、10 项逾期。另 10 项只补回 6 张按时回执，按时率在哪个范围？",
    "retrieval": "应找回 A 至 D，实际返回 A、A、B、C、E、F。去重后还缺哪份证据？",
    "invoice": "发票两行分别为六万元和四万元。只有第一行有验收单，分项和整体各能送审多少？",
    "tool": "11 点交接刀具，如何判断上午 10 点和交接瞬间分别用了哪一把？",
    "pilot": "两项试点都得 3.90 分，其中一项不能按原请求回查结果。能同时准入吗？",
}
# Keys follow the independent chapter order of Volume 02.
ENTERPRISE = tuple(PROMPTS)


def delivery():
    task = ("更正-01", "许老师")
    receipts = [None, ("更正-02", "许老师"), task]
    return [{"通知任务": task, "已提交": True, "已排队": True, "收件回执": receipt,
             "已证实送达": receipt == task} for receipt in receipts]


def correction():
    rows = []
    for unit, reviewer, effective in [("m³/h", None, None), ("L/s", None, None), ("L/s", "审核人甲", "10:00")]:
        candidate = 10 if unit == "m³/h" else 10 * 3600 // 1000
        history = [{"版本": 1, "值": 10, "单位": "L/s"}]
        if reviewer and effective:
            history.append({"版本": 2, "值": candidate, "单位": "m³/h", "核准人": reviewer, "生效时间": effective})
        rows.append({"原件": f"10 {unit}", "候选值": candidate, "显示单位": "m³/h",
                     "当前版本": history[-1]["版本"], "记录": history})
    return rows


def alias():
    rows = []
    for version, ids in [("旧版", ["P-101"]), ("新版", ["P-101", "P-107"])]:
        registry = {code: "东区主泵" for code in ids}
        for code in (None, "P-107"):
            if code:
                candidates = [code] if code in registry else []
            else:
                candidates = [key for key, name in registry.items() if name == "东区主泵"]
            rows.append({"版本": version, "输入编码": code, "候选": candidates})
    return rows


def device():
    # Events at or before the review time can participate in the join.
    critical = {"甲"}
    cutoff = "10:00"
    return [{"高温设备": name, "事件时间": when, "核读时点": cutoff,
             "升级响应": sorted(critical & {name}) if when <= cutoff else []}
            for name, when in [("甲", "10:00"), ("乙", "10:00"), ("甲", "10:01")]]


def ontime():
    total, known, late = 100, 80, 10
    rows = []
    for received in (0, 6, 10):
        confirmed = known + received
        unknown = total - late - confirmed
        rows.append({"补回按时回执": received, "已证实按时": confirmed, "未知": unknown,
                     "按时率范围（%）": [100 * n // total for n in (confirmed, confirmed + unknown)]})
    return rows


EXPERIMENTS = {"delivery": delivery, "correction": correction, "alias": alias, "device": device, "ontime": ontime}
