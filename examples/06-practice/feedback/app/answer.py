"""Two views on the same trusted snapshot. All customer text here is a fixed draft."""
from .case import Snapshot

MESSAGES = {
    "out_of_scope": "请交有权查看本次服务记录的同事核实。",
    "manual": "材料有缺项或冲突，请负责人核对后再答复。",
    "recorded": "已收到反馈，还需要研发核实原因。",
    "configuration": "研发记录指向配置问题，请配置岗继续核实。",
    "confirmed": "研发已确认缺陷，工单办理结果还需核对。",
    "tracked": "已关联处理工单，尚需核对修复是否发布。",
    "deployment_unknown": "修复版本已发布，交付同事还需核实您所在环境的安装情况。",
    "older": "修复已随 V2.1 发布。您报障的环境仍在使用 V2，请与交付同事安排升级和复测。",
    "installed": "已在您报障的环境安装修复版本，请按原步骤复测并反馈结果。",
    "verified": "您报障的环境已安装修复版本，按原步骤导出表格并包含附表已复测通过。",
    "retest_failed": "您报障的环境已安装修复版本，按原步骤复测仍有问题，需要研发继续跟进。",
}


def draft(snapshot: Snapshot, role, key):
    evidence = snapshot.support(role, key)
    state = evidence["status"]
    # Do not put provenance, internal numbers, or other tenants in the outgoing draft.
    text = MESSAGES[state]
    if state == "older":
        release = next(snapshot.rows[i] for i in evidence["proof"]
                       if snapshot.rows[i]["source"] == "release")
        text = text.replace("V2.1", release["version"])
    if state in ("older", "verified"):
        material = next(snapshot.rows[i] for i in evidence["proof"]
                        if snapshot.rows[i]["source"] == "material")
        if state == "verified" and material.get("step") != "XLSX+附表":
            text = "您报障的环境已安装修复版本，按原步骤复测通过。"
    return {"draft": text, "sent": False, "internal": evidence}


def next_action(case, *, lookup, linked=False, can_link=False, approved=False, can_create=False):
    """Recommendation only. The actual write path is the chapter 20 exercise."""
    if case["status"] in ("tracked", "older", "installed", "verified",
                           "deployment_unknown", "retest_failed"):
        return "already_linked"
    if case["status"] != "confirmed":
        return "manual"
    if lookup == "timeout":
        return "unknown"
    if lookup == "denied":
        return "incomplete"
    if linked:
        return "already_linked"
    if lookup == "empty":
        if not can_create:
            return "no_permission"
        return "submit_for_creation" if approved else "approval_required"
    if lookup.startswith("ticket:") and lookup[7:].strip():
        return "link:" + lookup[7:] if can_link else "no_permission"
    return "manual"
