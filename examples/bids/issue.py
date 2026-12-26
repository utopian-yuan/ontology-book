"""把每一步需要的教学合成件放在同一袋中。文件名、页号、原件版次各有各的作用。"""
from hashlib import sha256
from pathlib import Path
import json
import re
import argparse

HERE = Path(__file__).resolve().parent
ORIG = HERE / "originals"


def read(name):
    return (HERE / name).read_text(encoding="utf-8")


PACKS = json.loads(read("packs.json"))
CUTOFF = dict(zip(PACKS, (
    "2026-09-27", "2026-09-28", "2026-09-29", "2026-09-29", "2026-09-30",
    "2027-03-05", "2027-03-13", "2027-03-17", "2027-03-25", "2027-03-31",
    "2027-03-30",
), strict=True))


def raw(code):
    return (ORIG / (code + ".md")).read_text(encoding="utf-8")


def record(code):
    meta, *parts = raw(code).strip().split("\n## ")
    at, seen = re.search(r"事项日期 (\S+)　来源首次可查 (\S+)", meta).groups()
    fields = dict(part.strip().split("\n\n", 1) for part in parts)
    assert len(fields) == len(parts)
    return at, seen, fields


def packet(number):
    items = {p.name: p.read_bytes() for p in sorted((HERE / "sheets" / number).glob("00-*.md"))}
    for key in PACKS[number]["originals"]:
        items[key + ".md"] = raw(key).encode()
    return items


def handoff():
    """另取交接副本。随机感来自固定的无业务含义编号，复验时仍能按正式号对照。"""
    names = ["HT-A", "HT-E", "YS-A", "YS-E", "RM-E", "BC-E", "QD-E",
             "H-W", "HX", "ORG", "Q-2", "TECH", "Z2-G1", "Z2"]
    codes = ("档427", "档153", "档834", "档605", "档712", "档291", "档586",
             "档948", "档361", "档224", "档762", "档498", "档632", "档195")
    swap = dict(zip(names, codes, strict=True))
    pattern = re.compile("|".join(map(re.escape, sorted(swap, key=len, reverse=True))))
    for name, contents in packet("09").items():
        s = contents.decode()
        s = s.replace("选择 A 与 E", "选择海岚物流与启衡装备两项业绩")
        s = s.replace("交卷后只遮住第 17 页，仍保留档案原件，重新判断。其他登记不变。", "")
        s = pattern.sub(lambda m: swap[m[0]], s)
        if name == "00-题面.md":
            s += ("\n本次只审这份独立练习稿。档号已重新编排，仍可按合同号、立项号和正文定位。"
                  "材料清单可能列有本袋未附的文件，不能把清单当成文件正文。交卷后才发变式。\n")
        yield swap.get(name[:-3], name[:-3]) + ".md", s.encode()


def envelopes():
    for name in PACKS:
        if name != "09":
            yield name, packet(name)
    yield "09-交接首答", dict(sorted(handoff()))
    yield "09-交卷后再发", {"变式.md": ("# 独立副本\n\n只遮住同一稿第 17 页的正文，卷内引用、"
                                        "原件与其他登记均保持不变。写出仍能确认的分项、待核上限和补查办法。"
                                        "分别记录首答和复答，核查所花的时间。\n").encode()}
    for name in ["试卷甲", "试卷乙"]:
        yield name, {p.name: p.read_bytes() for p in sorted((HERE / "sheets" / "另行试做" / name).glob("*.md"))}


def check():
    inventory = json.loads(read("inventory.json"))
    assert len(inventory) == 56
    assert {p.name: sha256(p.read_bytes()).hexdigest() for p in ORIG.glob("*.md")} == inventory
    assert [len(pack["originals"]) for pack in PACKS.values()] == [4, 9, 1, 1, 28, 36, 39, 41, 43, 46, 13]
    for key, pack in PACKS.items():
        codes = set(pack["originals"])
        assert len(codes) == len(pack["originals"])
        assert ({"HX", "H-W"} & codes) == ({"HX", "H-W"} if key == "09" else set())
        assert not ({"Z2-G1", "QD-B"} & codes) if key in ("04", "05") else True
        for code in codes:
            at, seen, _ = record(code)
            assert at <= seen <= CUTOFF[key], (key, code, at, seen)
    assert set(PACKS["01"]["originals"]) == {"ORG", "X1", "Z1", "Z1-V2"}
    assert not {"Z1-V3", "R1"} & set(PACKS["02a"]["originals"])
    assert PACKS["02b1"]["originals"] == ["Z1-V3"] and PACKS["02b2"]["originals"] == ["R1"]
    first = dict(handoff())
    assert len(first) == 15
    body = "\n".join(data.decode() for data in first.values())
    assert not re.search(r"\b(?:HT|YS|RM|BC|QD)-[A-G]\b|遮住|答案|选择 A 与 E", body)
    assert "档153" in body and "档427" in body and "第 17 页" in body
    assert len(list(envelopes())) == 14


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, help="新建一个空目录保存试卷，不覆盖已填答卷")
    args = parser.parse_args()
    check()
    if args.out:
        args.out.mkdir(parents=True, exist_ok=False)
        for key, contents in envelopes():
            folder = args.out / key
            folder.mkdir()
            for f, data in contents.items():
                (folder / f).write_bytes(data)
    print("56 件合成原件，九批材料。第一、二批分四步，交接首答与变式分发，另有两份独立卷。")
