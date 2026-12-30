"""本体工程实验室。先领材料，写下判断，再按主书章号或案例名复算。"""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
LAB = ROOT / "examples" / "lab"
sys.path.insert(0, str(LAB))
import workbench
import issue
from enterprise import ENTERPRISE, PROMPTS

CASES = {
    "education": "教育标逐行核对（含独立卷答案）", "two-scans": "两份扫描的七种登记条件",
    "trace": "从验收签署页到查询服务", "compare": "同一行用档案、页码与规则分别判断",
    "delay": "到期、未验收和待查", "pump": "SHACL 目标范围", "scope": "偏差约束的对象",
    "batch": "交接清单和缺号", "timeout": "任务超时后的三次查证", "retrieval": "证据去重与召回",
    "delivery": "更正提交与通知送达", "correction": "参数更正与版本", "alias": "显式编码与别名",
    "device": "同一设备与核读时点", "ontime": "缺回执时的按时率范围",
    "invoice": "合同、发票行与验收凭证", "tool": "换刀前后", "pilot": "试点加权得分",
}

def routes():
    items = json.loads((ROOT / "examples/manifest.json").read_text(encoding="utf-8"))["items"]
    commands = {}
    for item in items:
        if item["id"] in ("ch02-core", "ch03-scope"):
            n, task = (2, "library") if item["id"] == "ch02-core" else (3, "list")
            commands[n] = next(c for c in item["commands"] if c[2:3] == [task])
        elif item["id"].startswith("bids-") or item["id"] == "chapter-practice":
            for cmd in item["commands"]:
                if cmd[1] in ("examples/bids/lab.py", "examples/lab/chapters.py") and cmd[2].isdigit():
                    commands[int(cmd[2])] = cmd
    if set(commands) != set(range(1, 40)):
        raise ValueError("请核对主书章节和实验清单")
    return commands


def take(number, target):
    # Only one envelope per run. Never overwrite a learner's answers.
    for name, files in issue.envelopes():
        if name == number:
            target.mkdir(parents=True, exist_ok=False)
            for filename, data in files.items():
                (target / filename).write_bytes(data)
            print(f"已取 {name}，共 {len(files)} 件。请将首答另存。")
            return
    raise ValueError("未找到该袋。请用 python lab.py list 核对袋名。")


def run(command):
    if (command[0] != "python" or not command[1].startswith("examples/") or
            not command[1].endswith(".py") or
            not (ROOT / command[1]).resolve().is_relative_to(ROOT / "examples")):
        raise ValueError("未识别的实验路径")
    return subprocess.call([sys.executable, *command[1:]], cwd=ROOT)


def unique_fields(pairs):
    # Check each JSON object before constructing a dict discards earlier values.
    fields = {}
    for key, value in pairs:
        if key in fields:
            raise ValueError(f"发票输入含重复字段：{key}")
        fields[key] = value
    return fields


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("list", help="查找章号、题袋和案例")
    guide = commands.add_parser("guide", help="只看本章试题，不取答案")
    guide.add_argument("number", type=int, choices=range(1, 40))
    take_cmd = commands.add_parser("take", help="只领一袋题，写入指定新目录")
    take_cmd.add_argument("number")
    take_cmd.add_argument("target", type=Path)
    chapter = commands.add_parser("chapter", help="按当前章号复算，包含答案")
    chapter.add_argument("number", type=int, choices=range(1, 40))
    for command in (guide, chapter):
        command.add_argument("--volume", choices=("01", "02"), default="01", help="册号，默认 01")
    chapter.add_argument("--stage", choices=("01", "02a", "02b1", "02b2", "试卷甲", "试卷乙", "all"),
                         help="第 4 章只看本轮，默认 01。独立卷交完再选 all。")
    chapter.add_argument("--draft", type=Path, help="第 4 章初审可读取另存的 Z1-V2.md")
    case = commands.add_parser("case", help="运行独立变式")
    case.add_argument("key", choices=CASES)
    case.add_argument("--input", type=Path, help="仅 invoice 可传自改的 JSON 文件")
    commands.add_parser("verify", help="源码核对实验，独立实验包核对文件摘要")
    args = parser.parse_args()
    try:
        if args.action == "list":
            print("先取一袋。可选", "、".join(name for name, _ in issue.envelopes()))
            print("01 册第 1 至 3 章从馆藏和续订问题入手。第 4 章默认只核 01。后续沿两次投标复算。")
            print("只读题目用 python lab.py guide 章号。交卷后用 python lab.py chapter 章号。")
            print("02 册领题用 python lab.py guide 章号 --volume 02。写完再按案例名复算。")
            for number, key in enumerate(ENTERPRISE, 1):
                print(f"02 册 {number:02} 章  {key:14}{CASES[key]}")
            print("其他实验")
            for name, title in CASES.items():
                if name in ENTERPRISE:
                    continue
                print(f"{name:14}{title}")
        elif args.action in ("guide", "chapter") and args.volume == "02":
            if args.number > len(ENTERPRISE):
                parser.error("02 册只有 1 至 14 章")
            key = ENTERPRISE[args.number - 1]
            if args.action == "guide":
                print(f"02 册第 {args.number} 章　{PROMPTS[key]}")
                print(f"写完再运行 python lab.py case {key}")
            else:
                if args.stage or args.draft:
                    parser.error("--stage 和 --draft 只用于 01 册第 4 章")
                print(f"02 册第 {args.number} 章", file=sys.stderr)
                print(json.dumps(workbench.experiment(key), ensure_ascii=False, indent=2))
        elif args.action == "guide":
            data = json.loads((ROOT / "examples/manifest.json").read_text(encoding="utf-8"))
            print(f"01 册第 {args.number} 章")
            print(data["chapter_prompts"][str(args.number)])
            print(f"写完再运行 python lab.py chapter {args.number}")
        elif args.action == "take":
            take(args.number, args.target)
        elif args.action == "chapter":
            print(f"01 册第 {args.number} 章", file=sys.stderr)
            if args.number == 4:
                stage = args.stage or "01"
                if args.draft and stage != "01":
                    parser.error("副本只用于 01 初审")
                if stage != "all":
                    print(json.dumps(workbench.review(stage, args.draft), ensure_ascii=False, indent=2))
                    if stage == "01":
                        print("保留本次答卷，下一袋用 python lab.py take 02a ../追查")
                    return 0
            elif args.stage or args.draft:
                parser.error("--stage 和 --draft 只用于第 4 章")
            return run(routes()[args.number])
        elif args.action == "verify":
            index = ROOT / "lab-index.json"
            if index.is_file():
                data = json.loads(index.read_text(encoding="utf-8"))
                for name, expected in data["files"].items():
                    src = (ROOT / name).resolve()
                    if not src.is_relative_to(ROOT) or sha256(src.read_bytes()).hexdigest() != expected:
                        raise ValueError(f"请核对 {name}")
                print(data["revision"], len(data["files"]), "件与实验包清单一致。未执行章例。")
            else:
                return run(["python", "examples/verify_all.py", "--check"])
        elif args.action == "case":
            if args.input and args.key != "invoice":
                parser.error("只有 invoice 接受 --input")
            result = (workbench.invoice(json.loads(args.input.read_text(encoding="utf-8"),
                                                object_pairs_hook=unique_fields))
                      if args.input else workbench.experiment(args.key))
            print(json.dumps(result, ensure_ascii=False, indent=2))
    except ImportError as err:
        parser.error(f"{err}。请在本版根目录运行 python -m pip install -r requirements.txt")
    except (KeyError, TypeError, ValueError, OSError) as err:
        parser.error(str(err))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
