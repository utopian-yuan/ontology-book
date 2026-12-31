"""Compare the served edition to the checkout after Pages deployment."""
from hashlib import sha256
import json
from pathlib import Path
import sys
from time import sleep
from urllib.parse import quote
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]


def verify(base):
    release = json.loads((ROOT / "books/releases.json").read_text(encoding="utf-8"))

    def read(path):
        url = base.rstrip("/") + "/" + quote(path)
        with urlopen(url, timeout=45) as response:
            return response.read()

    artwork = []
    for path, suffix in (("index.html", ""), ("README.en.html", ".en")):
        page = read(path).decode("utf-8")
        images = (f"images/readme/series{suffix}.png", f"images/readme/learning-map{suffix}.svg")
        images += (f"images/readme/series{suffix}-small.png",)
        artwork.extend(images)
        for expected in (release["series"], release["current_lab"] + ".zip", "images/qq-group.webp",
                         "images/wechat-group.jpg", "1135415755", *images):
            if expected not in page:
                raise ValueError(f"{path} is missing {expected}")
        if page.index("images/wechat-group.jpg") > page.index("images/qq-group.webp"):
            raise ValueError(f"{path} must list WeChat before QQ")
    assets = {v["path"]: v["sha256"] for v in release["volumes"]}
    assets.update({name + ".zip": digest for name, digest in release["labs"].items()})
    for path in ("ontology-book.pdf", "OE39-20261226-01.zip", "books/releases.json", "images/qq-group.webp", "images/wechat-group.jpg", "scripts/reader.js", *artwork):
        assets[path] = sha256((ROOT / path).read_bytes()).hexdigest()
    assets["style.css"] = sha256((ROOT / "scripts/style.css").read_bytes()).hexdigest()
    current = json.loads((ROOT / "book/practice/v216/manifest.json").read_text(encoding="utf-8"))
    assets[current["pdf"]] = current["sha256"]
    for path, digest in assets.items():
        if sha256(read(path)).hexdigest() != digest:
            raise ValueError(f"Different published bytes for {path}")
    print(f"Verified two home pages and {len(assets)} assets at {base}")


if __name__ == "__main__":
    for attempt in range(5):
        try:
            verify(sys.argv[1])
            break
        except (OSError, ValueError) as error:
            if attempt == 4:
                raise
            print(f"Waiting for Pages: {error}")
            sleep(15)
