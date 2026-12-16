"""第 23 章。按本例保存的请求记录查明答复来自哪一次调用。本例不向外发请求。"""
import argparse
import json
from pathlib import Path

from check_fields import DATA, map_request, observe


def reconcile(request, exchange):
    if request["outcome"] != "payload_ready":
        return "not_submitted"
    if not exchange or exchange["local_key"] != request["request_key"]:
        return "outcome_unknown"
    if request["body"] != exchange["sent"]:
        return "requires_inspection"
    return observe(request, exchange["reply"])


def calculate():
    data = json.loads(DATA.read_text(encoding="utf-8"))
    request = map_request(data)
    # 同步调用留下的一份合成存根。local_key 和 sent 都只存在本地。
    record = {
        "local_key": "K17",
        "sent": {"productID": 12, "project": 34, "title": "V2 导出 XLSX 失败",
                 "openedBuild": [55]},
        "reply": {"status": "success", "id": 901},
    }
    changed = {**data, "case": {**data["case"], "evidenceRevision": "v2"}}
    return {
        "本次答复": reconcile(request, record),
        "无答复": reconcile(request, None),
        "另一笔答复": reconcile(request, {**record, "local_key": "K18"}),
        "发出内容有异": reconcile(request, {**record, "sent": {**record["sent"], "project": 78}}),
        "证据换版": reconcile(map_request(changed), None),
        "号码类型有异": reconcile(request, {**record, "reply": {"status": "success", "id": "901"}}),
    }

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
