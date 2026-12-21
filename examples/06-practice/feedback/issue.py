"""Write self-contained exercise envelopes. Deliberately omit code, answers and later rows."""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DAYS = (
    ("01", "05 15:00", "甲来追问了。请给甲拟一份答复，写明下一次询问要找谁，还缺什么。另给产品同事数反馈、分诊及已经确认归因的缺陷。"),
    ("02", "05 17:00", "重新回答第一袋的两个问题，交一份变与不变的清单。给有权查单的同事列出已有的依据和仍待核准的动作。"),
    ("03", "06 09:15", "乙的客服要一段答复。再由产品组独立判断两封来信应怎样分诊，分别写出理由。"),
    ("04", "08 10:30", "仅这一次，假定交付与复测资料暂未送到。请给两位客服各拟一句可以立即答复的话，再分别写下要找谁查什么。"),
    ("05", "08 10:30", "两位客服分别草拟一段进度答复，给研发列出仍需跟进的生产环境。请给出改变其中一份答复的最小变式。"),
    ("06", "08 10:30", "换一名接手人。请只依据本袋，给两位客服分别拟答，并给研发组列出仍需跟进的生产环境。交卷时附能使自己推翻原判断的一份材料。"),
)
RULES = """
所有原件均为合成。以每行的来源、批次及记录号定位，at 是发生时刻，seen 是首次可查时刻。统一用北京时间，起点计入，终点排除。只用截至题面时刻且已经核准的记录，每袋独立。没有列出的后续动作不可自行补全。未写材料版时，原件版为 1。每行所属岗位见 sources。

只拟稿，不发送，不写入。客服只查本账号对应的客户，不透露别人的材料。产品可为本项目核对分诊记录，研发只领本项目的生产环境名单。保留客户的来信、补充材料及退回记录。产品每次分派记一次，技术原因由研发确认。查单要核项目和缺陷号。办理另需单独委托和相应批准。

对于已经交来的资料，请结合服务范围、发布清单、部署、当前环境核对单和复测原件判断。交付资料完整时，本次指定范围内没有未列的部署或回退。安装成功须与核对单的 active 相符，缺一留待核查。只有原反馈所指环境安装相应修复，客户再按原操作成功复测，才可以确认这项操作复测通过。其他原因交对应岗位处理。

请在自己的答卷上记下首次判断、所用原件号、缺件、下一步、起止时间、实际动手分钟和获得过的提示。保留首次答卷后才能领下一袋。
"""


def envelopes():
    for no, day, question in DAYS:
        source = "holdout" if no == "06" else "inputs"
        case = json.loads((ROOT / source / "records.json").read_text(encoding="utf-8"))
        case["as_of"] = "2030-04-" + day
        excluded = {"install", "inventory", "retest"} if no == "04" else set()
        case["rows"] = [r for r in case["rows"] if max(r["at"], r["seen"]) <= case["as_of"]
                        and r["source"] not in excluded]
        intro = f"# 第 {no} 袋　{case['batch']}\n\n{case['as_of']}，项目 {case['roles']['engineer']}。{question}\n"
        yield no, {"题面.md": (intro + RULES).encode(),
                   "records.json": (json.dumps(case, indent=2, ensure_ascii=False) + "\n").encode()}


def write(directory):
    directory.mkdir(parents=True, exist_ok=False)
    for no, docs in envelopes():
        sub = directory / no
        sub.mkdir()
        for name, content in docs.items():
            (sub / name).write_bytes(content)


def check(directory=None):
    pattern = [11, 14, 18, 20, 26, 24]
    all_counts = []
    for no, docs in envelopes():
        if directory:
            sub = directory / no
            if {p.name: p.read_bytes() for p in sub.iterdir()} != docs:
                raise ValueError("题袋有缺件、改动或附带了别的文件 " + no)
        case = json.loads(docs["records.json"])
        ids = {r["id"] for r in case["rows"]}
        if any(r["at"] > case["as_of"] or r["seen"] > case["as_of"] for r in case["rows"]):
            raise ValueError(no)
        forbidden = {"01": {"R2", "E2"}, "02": {"K17"}, "03": {"R3", "K28"},
                     "04": {"I1", "I2", "I3", "H2", "N1", "N2"}, "06": {"F17", "F18"}}
        if forbidden.get(no, set()) & ids or (no == "06") != (case["batch"] == "FB-2"):
            raise ValueError(no)
        all_counts.append(len(case["rows"]))
    if all_counts != pattern:
        raise ValueError(all_counts)
    return all_counts


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--to", type=Path, help="输出到新的空目录，拒绝覆盖旧答卷")
    group.add_argument("--verify", type=Path, help="核对已经单发的资料目录")
    parser.add_argument("--check", action="store_true", help="核对行数、对象和截止时刻")
    args = parser.parse_args()
    if args.to:
        write(args.to)
    print(json.dumps({"counts": check(args.to or args.verify)}, ensure_ascii=False))
