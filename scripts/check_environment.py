"""Run before building a site for full publication checks."""
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
import re
import shutil


def check_dates(chinese, english, today):
    zh = re.search(r"微信读者群\s+请在 \*\*(\d+) 年 (\d+) 月 (\d+) 日前", chinese)
    en = re.search(r"WeChat reader group\s+Scan the code in WeChat \*\*before ([A-Za-z]+ \d+, \d{4})", english)
    if not zh or not en:
        raise ValueError("请核对两份 README 的微信入群日期和提示格式")
    expiry = date(*map(int, zh.groups()))
    if datetime.strptime(en[1], "%B %d, %Y").date() != expiry:
        raise ValueError("两份 README 的微信入群日期不一致")
    if expiry <= today + timedelta(days=7):
        print(f"::warning::请复核微信群码（公告为 {expiry} 前有效）及 QQ 备用入口")


if __name__ == "__main__":
    missing = [tool for tool in ("pandoc", "pdfinfo", "pdfdetach", "pdftotext") if not shutil.which(tool)]
    if missing:
        raise SystemExit("请安装 Pandoc 和 Poppler 并检查 PATH，缺少 " + ", ".join(missing))
    root = Path(__file__).resolve().parents[1]
    check_dates((root / "README.md").read_text(encoding="utf-8"),
                (root / "README.en.md").read_text(encoding="utf-8"),
                datetime.now(timezone(timedelta(hours=8))).date())
