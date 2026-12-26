"""可选的本地重读。需要 Poppler、Tesseract 5 及 chi_sim。重跑只写新目录。"""
import argparse
from hashlib import sha256
from pathlib import Path
import json
import re
import subprocess
import csv
from io import StringIO

HERE = Path(__file__).resolve().parent / "pages"


def capture(args):
    return subprocess.check_output([str(x) for x in args])


def scan(dest, languages, mode):
    dest.mkdir(parents=True, exist_ok=False)
    pages = []
    data = {"tool": capture(["tesseract", "--version"]).decode().splitlines()[0],
            "psm": mode, "dpi": 288, "scale": 4, "lang": "chi_sim", "pages": pages}
    for number in (1, 2):
        png = HERE / f"LB-B-{number}.png"
        words = []
        args = ["tesseract", png, "stdout", "-l", "chi_sim", "--psm", str(mode)]
        if languages:
            args += ["--tessdata-dir", languages]
            data["language_sha256"] = sha256((languages / "chi_sim.traineddata").read_bytes()).hexdigest()
        tsv = capture(args + ["-c", "tessedit_create_tsv=1"]).decode()
        for r in csv.DictReader(StringIO(tsv), delimiter="\t", quoting=csv.QUOTE_NONE):
            if r["level"] != "5" or not r["text"].strip():
                continue
            x, y, w, h = [int(r[k]) for k in ("left", "top", "width", "height")]
            words.append([r["text"], x, y, x + w, y + h, round(float(r["conf"]), 2)])
        pages.append({"sha256": sha256(png.read_bytes()).hexdigest(), "words": words})
    (dest / "ocr.json").write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    cells = json.loads((HERE / "cells.json").read_text(encoding="utf-8"))
    got = compare(data, cells)
    print(f"按整页分词并落回单元格，{sum(x[-1] for x in got)}/{len(got)}")
    for x in got:
        if not x[-1]:
            print("回查", x)
    # 单独重读每一格，不把预期字符传给 OCR。
    rows = []
    for cell in cells:
        left, top, right, bottom = cell["box"]
        # Poppler 只把原生页按图像渲染，不在这个步骤提取字符。
        crop = capture(["pdftoppm", "-png", "-singlefile", "-r", 288, "-f", cell["page"],
                        "-x", left*4+6, "-y", top*4+6, "-W", (right-left)*4-12,
                        "-H", (bottom-top)*4-12, HERE / "LB-B.pdf"])
        args = ["tesseract", "stdin", "stdout", "-l", "chi_sim", "--psm", "7"]
        if languages:
            args += ["--tessdata-dir", languages]
        out = subprocess.run([str(x) for x in args], input=crop, stdout=subprocess.PIPE,
                             stderr=subprocess.PIPE, check=True).stdout.decode()
        out = re.sub(r"\s+", "", out)
        rows.append([cell["page"], cell["row"], cell["column"], out])
    (dest / "ocr-cells.json").write_text(json.dumps(rows, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("按给定格位逐格重读",sum(r[-1] == c["text"] for r,c in zip(rows,cells)), "/", len(cells))
    for r,c in zip(rows,cells):
        if r[-1]!=c["text"]:
            print("逐格回查",r,c["text"])


def compare(data, cells):
    got = []
    for cell in cells:
        pn = cell["page"]
        x0, y0, x1, y1 = [i * data["scale"] for i in cell["box"]]
        text = "".join(word[0] for word in data["pages"][pn-1]["words"]
                       if x0 < (word[1]+word[3])/2 < x1 and y0 < (word[2]+word[4])/2 < y1)
        got.append([pn, cell["row"], cell["column"], text, cell["text"], text == cell["text"]])
    return got


if __name__ == "__main__":
    arg = argparse.ArgumentParser(description=__doc__)
    arg.add_argument("--out", type=Path, required=True)
    arg.add_argument("--lang-dir", type=Path)
    arg.add_argument("--psm", type=int, default=11, choices=[6,11])
    opts = arg.parse_args()
    scan(opts.out, opts.lang_dir, opts.psm)
