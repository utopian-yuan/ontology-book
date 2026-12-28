"""Build a separate, deterministic lab download. Never include either manuscript."""
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from build_materials import ROOT, ALLOWED, LAYOUT_SAMPLES
from check_publication_files import rejection_reason

REVISION = json.loads((ROOT / "book/manifest.json").read_text(encoding="utf-8"))["online_revision"]
NAME = REVISION + ".zip"
TOP = {"lab.py", "LICENSE", "NOTICE", "requirements.txt"}


def contents(tracked):
    files = {}
    for src in tracked:
        name = src.relative_to(ROOT).as_posix()
        if name not in TOP and not name.startswith("examples/"):
            continue
        if name in {"examples/verify_all.py", "examples/results.json"}:
            continue
        if src.suffix == ".md" and not name.startswith(("examples/bids/originals/", "examples/bids/sheets/")):
            continue
        if (rejection_reason(name) or src.is_symlink() or not src.resolve().is_relative_to(ROOT)
                or (name not in TOP and name not in LAYOUT_SAMPLES and src.suffix not in ALLOWED)):
            raise ValueError(f"Review lab input {name}")
        files[name] = src.read_bytes()
    if not (TOP | LAYOUT_SAMPLES | {"examples/lab/invoice.json", "examples/lab/workbench.py",
                                   "examples/manifest.json", "examples/practice/claims.py"}) <= files.keys():
        raise ValueError("Lab files missing")
    manifest = json.loads(files["examples/manifest.json"])
    manifest["items"] = [item for item in manifest["items"] if item["id"] != "verify-all"]
    files["examples/manifest.json"] = (json.dumps(manifest, indent=2, ensure_ascii=False) + "\n").encode()
    files["开始实验.txt"] = f"""《本体工程》实验室 {REVISION}  袁梦伟、马金龙  广州启明致远
这是教学数据、代码和工作表。另取主书与进阶读本阅读。含参考结果，首次试做只发题袋。
在含 lab.py 的目录打开终端。使用 Python 3.12，图查询和完整章例需要先安装依赖。
python3 lab.py verify
python3 lab.py list
python3 lab.py guide 4
python3 lab.py take 01 ../我的初审
把三行依据和初审判断另存后，只核 01
python3 lab.py chapter 4
把领到的 Z1-V2.md 另存为根目录下的副本.md。在第 10 页把“双方签署”改为“未签认”。
python3 lab.py chapter 4 --draft 副本.md
下一轮逐袋领取，先写预期，再取新稿。先核本轮，最后才看全章。
python3 lab.py take 02a ../查档
python3 lab.py chapter 4 --stage 02a
python3 lab.py take 02b1 ../复审
python3 lab.py chapter 4 --stage 02b1
python3 lab.py take 02b2 ../签认
python3 lab.py chapter 4 --stage 02b2
另取试卷甲和试卷乙，分别做完才核对。
python3 lab.py take 试卷甲 ../甲
python3 lab.py take 试卷乙 ../乙
python3 lab.py chapter 4 --stage all
换到独立例题或证据实验
python3 lab.py case invoice
python3 -m pip install -r requirements.txt
python3 lab.py case trace
空表位于 examples/lab/templates。请把答卷和修改过的输入另存。
本包 verify 只核对内置文件摘要。完整汇总、图文和网页校验在源码仓完成。
""".encode()
    hashes = {k: sha256(v).hexdigest() for k, v in sorted(files.items())}
    files["lab-index.json"] = (json.dumps({"revision": REVISION, "files": hashes},
                                         indent=2, ensure_ascii=False) + "\n").encode()
    return files


def build(out: Path, tracked):
    files = contents(tracked)
    with ZipFile(out / NAME, "w") as bundle:
        for name, data in sorted(files.items()):
            info = ZipInfo(f"{REVISION}/{name}", (2026, 12, 27, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            bundle.writestr(info, data, compress_type=ZIP_DEFLATED, compresslevel=9)
