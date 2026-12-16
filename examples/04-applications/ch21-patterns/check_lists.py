"""第 21 章。用资料室登记和四笔申请比较查询及待核名单。"""
import argparse
import json
import sqlite3
from pathlib import Path

# 表 21-2 和独立的日期登记。末列只说明签发日期栏是否填过。
CARDS = [
    ("D1", "编目室旧规", "T7", "O7", "普通馆员", True),
    ("D2", "元数据组手册", "T7", "O7", "普通馆员", True),
    ("D3", "外馆编目室通讯", "T8", "O8", "普通馆员", True),
    ("D4", "馆藏清点", "T7", "O9", "普通馆员", False),
    ("D5", "元数据组人员安排", "T7", "O7", "仅人事", None),
]
POLICY = """
WITH items(id, amount, exempt) AS (
  VALUES ('P1',1200,0), ('P2',1200,1),
         ('P3',800,0), ('P4',1000,NULL)
)
SELECT id, CASE
  WHEN amount < ? OR exempt = 1 THEN 'out'
  WHEN exempt = 0 THEN 'review'
  ELSE 'check'
END AS decision FROM items ORDER BY id;
"""


def calculate():
    visible = [row for row in CARDS if row[4] == "普通馆员"]
    topic = [r for r in visible if r[2] == "T7"]
    results = {
        "标题": [r[0] for r in visible if "编目室" in r[1]],
        "主题": [r[0] for r in topic],
        "签发": [r[0] for r in visible if r[3] == "O7"],
        "主题内缺日期": [r[0] for r in topic if r[5] is False],
    }
    db = sqlite3.connect(":memory:")
    try:
        for limit in (1000, 1500):
            results[str(limit)] = dict(db.execute(POLICY, (limit,)))
    finally:
        db.close()
    return results

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="与随书答案比较")
    args = parser.parse_args()
    result = calculate()
    if args.check:
        expected = Path(__file__).with_suffix(".json").read_text(encoding="utf-8")
        if result != json.loads(expected):
            raise SystemExit(f"本次结果与参考答案不同 {result!r}")
    print(json.dumps(result, ensure_ascii=False, indent=2))
