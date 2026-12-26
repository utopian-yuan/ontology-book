"""Check the files in this book bundle with the standard library only."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path, PurePosixPath


EDITION = "OE39-20261226-01"
ROOT = Path(__file__).resolve().parent


def verify(root: Path = ROOT) -> dict:
    manifest = root / "edition.json"
    if not manifest.is_file():
        raise ValueError("找不到 edition.json。请在解压后的同版资料根目录运行。源码工作树尚未封包。")
    data = json.loads(manifest.read_text(encoding="utf-8"))
    if data.get("edition") != EDITION or data.get("format") != 1:
        raise ValueError("资料版号或清单格式不符，请整包重新解压。")
    files = data.get("files", {})
    if not files or len(files) != data.get("count") or not {
        "book/manifest.json", "examples/results.json", "先读我.md", "verify_materials.py",
        "投标试做/09-交卷后再发/变式.md", "投标试做/09-交接首答/00-题面.md",
        "投标试做/试卷甲/送审稿摘录.md", "投标试做/试卷乙/送审稿摘录.md",
        *(f"投标试做/{i}/00-题面.md" for i in ("01", "02a", "02b1", "02b2", "03", "04", "05", "06", "07", "08")),
        *(f"分批试做/{i:02}/{s}" for i in range(1, 7) for s in ("题面.md", "records.json")),
    }.issubset(files):
        raise ValueError("发行清单缺少必要项目。")
    errors = []
    for name, spec in files.items():
        rel = PurePosixPath(name)
        path = root / rel
        if (rel.is_absolute() or ".." in rel.parts or "\\" in name or str(rel) != name
                or path.is_symlink() or not path.resolve().is_relative_to(root.resolve())):
            raise ValueError(f"非本版文件路径 {name}")
        if not path.is_file():
            errors.append("缺件 " + name)
            continue
        content = path.read_bytes()
        if len(content) != spec["bytes"] or hashlib.sha256(content).hexdigest() != spec["sha256"]:
            errors.append("内容不同 " + name)
    # Other files (including readers' own answers and virtual environments) are
    # allowed outside the exercise envelopes. An envelope must not leak a hint.
    for packets in (root / "分批试做", root / "投标试做"):
        if not packets.is_dir() or packets.is_symlink():
            raise ValueError("题袋目录异常 " + packets.name)
        for p in packets.rglob("*"):
            rel = p.relative_to(root).as_posix()
            if not p.is_dir() and p.name != ".DS_Store" and rel not in files:
                errors.append("题袋多出文件 " + rel)
    if errors:
        raise ValueError("\n".join(errors))
    return {"edition": EDITION, "files_checked": len(files), "envelopes": 20, "bid_envelopes": 14,
            "sha256": "与随包清单一致", "source_authentication": False}


if __name__ == "__main__":
    try:
        print(json.dumps(verify(), ensure_ascii=False, indent=2))
    except (OSError, ValueError, KeyError, TypeError) as error:
        raise SystemExit(str(error)) from error
