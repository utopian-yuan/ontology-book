"""Regression tests for independent explanations, including deliberately ambiguous inputs."""
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile
from unittest.mock import patch

from build_lab import build, NAME, REVISION, ROOT
from build_materials import reader_files
sys.path.insert(0, str(ROOT))
import lab
from lab import workbench
import claims
import chapters
from reader_features import Sections, bid_form


class LabTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.scans = claims.replay()
        tracked = subprocess.check_output(["git", "-C", str(ROOT), "ls-files", "-z"])
        cls.files = [ROOT / os.fsdecode(p) for p in tracked.split(b"\0") if p]

    def test_scan_count_and_term(self):
        record = self.scans["two_pages"]
        self.assertEqual((record["scans"], record["rows"], record["terms"]), (2, 3, 1))
        self.assertFalse(self.scans["collected"]["asserted"])
        self.assertTrue(self.scans["published"]["asserted"])

    def test_literal_keeps_type(self):
        literal = self.scans["literal_page"]
        self.assertEqual(literal["invalid_page"], ["scan2"])
        self.assertFalse(literal["missing_page"])

    def test_missing_scan_and_missing_page(self):
        for kind, other in (("missing_page","missing_scan"), ("missing_scan","missing_page")):
            self.assertEqual(self.scans[kind][kind], ["scan2"])
            self.assertEqual(self.scans[kind]["shacl_focus"], ["scan2"])
            self.assertFalse(self.scans[kind][other])

    def test_other_contract_still_has_page(self):
        record = self.scans["other_contract"]
        self.assertEqual(record["other_statement"], ["scan2"])
        self.assertEqual((record["scans"], record["matching_scans"]), (2, 1))
        self.assertFalse(record["shacl_focus"])

    def test_invoice_evidence_scope(self):
        self.assertEqual([v["可送审金额（元）"] for v in workbench.invoices().values()],
                         [60000, "待复核", "待复核", 100000])
        data = json.loads((lab.LAB / "invoice.json").read_text(encoding="utf-8"))
        data["验收单"][0]["有效"] = False
        self.assertEqual(workbench.invoice(data)["缺证行"], ["A", "B"])
        data["票面金额"] = 1
        with self.assertRaises(ValueError):
            workbench.invoice(data)

    def test_ambiguous_references_do_not_depend_on_order(self):
        score = workbench.score
        for first, second in (("HT-A", "HT-B"), ("HT-B", "HT-A"), ("HT-A", "HT-A")):
            draft = score.read_draft("Z1-V2")
            draft.pages["11"] = draft.pages["11"].replace(
                "依据合同 HT-A。", f"依据合同 {first}。依据合同 {second}。")
            result = score.audit(draft)
            row = result["rows"][0]
            if first == second:
                self.assertEqual(row["status"], "确认")
            else:
                self.assertEqual((row["status"], result["S01"]), ("待核", 2))
                for detail in ("11", "HT-A", "HT-B"):
                    self.assertIn(detail, row["reason"])

    def test_final_days_are_order_independent(self):
        score = workbench.score
        original = "本合同范围于 2024-11-15 最终验收通过。"
        for other, reason in (("2026-09-30", "冲突"), ("2024-02-31", "无效"), ("日期未填", "无效")):
            second = original.replace("2024-11-15", other)
            for pair in (original + second, second + original):
                with self.subTest(pair=pair):
                    draft = score.read_draft("Z1-V2")
                    draft.pages["11"] = draft.pages["11"].replace(original, pair)
                    result = score.audit(draft)
                    row = result["rows"][0]
                    self.assertEqual((row["status"], result["S01"]), ("待核", 2))
                    for value in ("第 11 页", reason, other):
                        self.assertIn(value, row["reason"])
        draft = score.read_draft("Z1-V2")
        draft.pages["11"] = draft.pages["11"].replace(original, original * 2)
        self.assertEqual(score.audit(draft)["S01"], 4)

    def test_invoice_duplicate_keys_from_raw_text(self):
        raw = (lab.LAB / "invoice.json").read_text(encoding="utf-8")
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "copy.json"
            for key, old, new in (("有效", "true", "false"), ("金额", "60000", "60000"),
                                  ("单号", '"验-17"', '"验-18"'), ("票面金额", "100000", "1")):
                a, b = f'"{key}": {old}', f'"{key}": {new}'
                for pair in (a + ", " + b, b + ", " + a):
                    with self.subTest(pair=pair):
                        path.write_text(raw.replace(a, pair, 1), encoding="utf-8")
                        result = subprocess.run([sys.executable, str(ROOT / "lab.py"), "case", "invoice",
                                                 "--input", str(path)], text=True, capture_output=True)
                        self.assertEqual(result.returncode, 2)
                        self.assertIn(f"重复字段：{key}", result.stderr)
                        self.assertEqual(result.stdout, "")

    def test_project_conflicts_and_page_numbers(self):
        score = workbench.score
        draft = score.read_draft("Z1-V2")
        report = draft.pages["11"]
        draft.pages["11"] = report.replace("001", "002", 1)
        row = score.audit(draft)["rows"][0]
        self.assertEqual(row["status"], "退回")
        for pid in ("PRJ-2024-001", "PRJ-2024-002"):
            self.assertIn(pid, row["reason"])
        draft.pages["11"] = report + "项目 PRJ-2024-002　另一项目。"
        self.assertEqual(score.audit(draft)["rows"][0]["status"], "待核")

    def test_conflicting_project_numbers_on_contract(self):
        score = workbench.score
        draft = score.read_draft("Z1-V2")
        draft.pages["10"] = "HT-A，PRJ-2024-002。" + draft.pages["10"]
        row = score.audit(draft)["rows"][0]
        self.assertEqual(row["status"], "待核")
        self.assertIn("第 10 页", row["reason"])

    def test_duplicate_page_is_an_input_error(self):
        with TemporaryDirectory() as tmp:
            f = Path(tmp) / "copy.md"
            f.write_text(lab.issue.raw("Z1-V2") + "\n\n## 第 10 页　补记\n\n签署页。", encoding="utf-8")
            result = subprocess.run([sys.executable, str(ROOT / "lab.py"), "chapter", "4", "--draft", str(f)],
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, 2)
            self.assertIn("第 10 页", result.stderr)
            self.assertNotIn("Traceback", result.stderr)

    def test_invoice_rejects_bad_shapes_and_ambiguous_identifiers(self):
        raw = (lab.LAB / "invoice.json").read_text(encoding="utf-8")
        for field, invalid in (("验收单", {}), ("发票行", "A"), ("票面金额", 100000.0), ("合同", "教合-09 ")):
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, field):
                workbench.invoice(dict(json.loads(raw), **{field: invalid}))
        for field, bad in (("有效", "true"), ("有效", 1), ("单号", "验-17 "), ("单号", "验-17"),
                           ("工作包", " 包乙"), ("节点", "阶段成果　")):
            data = json.loads(raw)
            second = dict(data["验收单"][0], 单号="验-18", 工作包="包乙")
            second[field] = bad
            data["验收单"].append(second)
            with self.subTest(field=field, bad=bad), self.assertRaisesRegex(ValueError, field):
                workbench.invoice(data)

    def test_enterprise_decisions(self):
        for key in ("delivery", "correction", "alias", "device", "ontime"):
            self.assertIn(key, lab.CASES)
        run = workbench.experiment
        self.assertEqual([r["已证实送达"] for r in run("delivery")], [False, False, True])
        self.assertEqual([r["候选值"] for r in run("correction")], [10, 36, 36])
        self.assertEqual([r["当前版本"] for r in run("correction")], [1, 1, 2])
        self.assertEqual([r["候选"] for r in run("alias")], [["P-101"], [], ["P-101", "P-107"], ["P-107"]])
        self.assertEqual([r["升级响应"] for r in run("device")], [["甲"], [], []])
        self.assertEqual([r["按时率范围（%）"] for r in run("ontime")], [[80, 90], [86, 90], [90, 90]])

    def test_volume_routes_and_blind_guide(self):
        chapters = json.loads((ROOT / "book/practice/manifest.json").read_text(encoding="utf-8"))["chapters"]
        self.assertEqual(len(getattr(lab, "ENTERPRISE", [])), 14)
        for chapter, key in zip(chapters, lab.ENTERPRISE, strict=True):
            if chapter["lab"]:
                self.assertEqual(chapter["lab"], key)
            cmd = [sys.executable, "lab.py", "guide", str(chapter["chapter"]), "--volume", "02"]
            text = subprocess.check_output(cmd, cwd=ROOT, text=True)
            self.assertIn(f"case {key}", text)
            self.assertNotIn("可送审金额（元）", text)
        self.assertIn("01 册", subprocess.check_output(
            [sys.executable, "lab.py", "guide", "12"], cwd=ROOT, text=True))

    def test_historical_download_survives_new_build(self):
        with TemporaryDirectory() as tmp:
            build(Path(tmp), self.files)
            self.assertNotEqual(NAME, "OE-LAB-02.zip")
            self.assertEqual((Path(tmp) / "OE-LAB-02.zip").read_bytes(), (ROOT / "OE-LAB-02.zip").read_bytes())

    def test_trace_stops_for_different_reasons(self):
        rows = list(workbench.trace().values())
        self.assertEqual(rows[0]["服务返回"], [["YS-B", "2025-08-22"]])
        self.assertEqual([r["审核"] for r in rows[1:]], ["位置不符", "候选日期与签署结论不符", "等候审核"])
        self.assertFalse(any(r["服务返回"] for r in rows[1:]))
        self.assertEqual(rows[0]["实际截取"], rows[0]["声明引文"])
        self.assertEqual(rows[1]["实际截取"], "围" + rows[0]["实际截取"])

    def test_drafts_and_visibility(self):
        found = workbench.education()
        self.assertEqual([found[n]["points"] for n in ["V1", "V2", "V3", "试卷甲", "试卷乙"]],
                         [6,4,6,2,4])
        self.assertEqual([r["核项目与范围"] for r in workbench.compare().values()], ["退回","确认","待核"])
        checks = list(workbench.pump().values())
        self.assertEqual([r["形状通过"] for r in checks], [True, False, False, True])
        self.assertEqual([r["选中数"] for r in checks], [0, 1, 1, 1])
        self.assertEqual([r["违规数"] for r in checks], [0, 1, 1, 0])
        self.assertEqual(checks[0]["漏查"], ["P-101"])
        self.assertEqual(list(workbench.experiment("tool").values()),
                         [["T-118", "T-119", "待复核"], "待复核"])

    def test_independent_handout(self):
        with TemporaryDirectory() as tmp:
            target = Path(tmp) / "01"
            lab.take("01", target)
            self.assertEqual({p.stem for p in target.iterdir()}, {"00-题面","00-答卷","ORG","X1","Z1","Z1-V2"})
            with self.assertRaises(FileExistsError):
                lab.take("02a", target)
            first = Path(tmp) / "first"
            lab.take("09-交接首答", first)
            self.assertFalse((first / "变式.md").exists())

    def test_local_review_needs_only_cited_pages(self):
        score = workbench.score
        draft = score.read_draft("Z1-V2")
        with patch.object(score, "record", side_effect=AssertionError("读到袋外档案")):
            result = score.audit(draft, available=set(lab.issue.PACKS["01"]["originals"]))
            self.assertEqual(result["total"], 4)
            self.assertEqual([row["status"] for row in result["rows"]], ["确认", "确认", "退回"])
        with patch.object(score, "record", wraps=score.record) as reader:
            first = workbench.review("01")
            self.assertEqual([c.args[0] for c in reader.call_args_list], ["Z1-V2"])
            self.assertEqual(set(first), {"V2"})
            self.assertFalse(any(term in str(first) for term in ("V1", "V3", "试卷", "互换", "遮页")))
        with patch.object(score, "record", wraps=score.record) as reader:
            archived = workbench.review("02a")["档案核验"]
            self.assertEqual(archived["本稿验收段与哪份原件相符"], ["YS-B"])
            self.assertTrue(set(c.args[0] for c in reader.call_args_list) <= set(lab.issue.PACKS["02a"]["originals"]))

    def test_changed_evidence_on_one_page(self):
        score = workbench.score
        changes = [
            ("10", "双方签署", "未签认", "待核"),
            ("10", "双方签署", "未获双方签署", "待核"),
            ("11", "签署页齐全", "未签认", "待核"),
            ("11", "2024-11-15", "2024-02-31", "待核"),
            ("11", "2024-11-15", "2026-09-30", "待核"),
            ("11", "2024-11-15", "2026-09-27", "确认"),
            ("11", "2024-11-15", "2023-09-30", "退回"),
            ("11", "2024-11-15", "2023-10-01", "确认"),
            ("11", "委托方为海岚物流集团有限公司，承接方为", "承接方为海岚物流集团有限公司，委托方为", "退回"),
            ("11", "依据合同 HT-A", "依据合同 HT-E", "退回"),
        ]
        for page, old, new, expected in changes:
            with self.subTest(change=new):
                draft = score.read_draft("Z1-V2")
                self.assertIn(old, draft.pages[page])
                draft.pages[page] = draft.pages[page].replace(old, new)
                result = score.audit(draft)
                self.assertEqual(result["rows"][0]["status"], expected)
                self.assertEqual(result["S01"], 4 if expected == "确认" else 2)
                self.assertEqual(result["if_readable"], 2 if expected == "退回" else 4)

    def test_rejects_unrelated_drafts(self):
        for name in ("Z1-V1", "Z1-V3", "Z2-W2"):
            with self.assertRaises(ValueError):
                workbench.review("01", lab.issue.ORIG / (name + ".md"))
        source = lab.issue.raw("Z1-V2")
        with TemporaryDirectory() as tmp:
            f = Path(tmp) / "副本.md"
            for old, new in [("投标人  澄川数字", "投标人  澄川信息"), ("第 3 页 第 2 行", "第 3 页 第 7 行")]:
                f.write_text(source.replace(old, new), encoding="utf-8")
                with self.assertRaises(ValueError):
                    workbench.review("01", f)
            f.write_text(source.replace("双方签署", "未签认", 1), encoding="utf-8")
            self.assertEqual(workbench.review("01", f)["V2 练习副本"]["确认分"], 2)

    def test_index_does_not_reveal_verdict(self):
        index = Sections("教育标")
        index.feed(bid_form() + '<p hidden><span>隐去的意见</span></p><p>保留正文</p>')
        content = "".join(part[2] for part in index.sections)
        for word in ("HT-B", "报告对象不符", "本行证据相符", "隐去的意见"):
            self.assertNotIn(word, content)
        self.assertIn("启衡", content)
        self.assertIn("保留正文", content)

    def test_chapter_stops(self):
        book = json.loads((ROOT / "book/manifest.json").read_text(encoding="utf-8"))
        prompts = json.loads((ROOT / "examples/manifest.json").read_text(encoding="utf-8"))["chapter_prompts"]
        self.assertEqual(set(map(int, prompts)), set(lab.routes()))
        for item in book["items"]:
            if item["kind"] != "chapter":
                continue
            n = item["number"]
            text = (ROOT / "book" / item["path"]).read_text(encoding="utf-8")
            self.assertIn(prompts[str(n)], text)
            self.assertIn(f"python lab.py chapter {n}", text)
        self.assertNotIn("遮住", prompts["39"])
        self.assertEqual([x["五月借出次数"] for x in chapters.library().values()], [3, 3, 4])
        self.assertEqual(chapters.identity()["不同报告数"], 1)
        self.assertEqual([v["角色"] for v in chapters.appointments().values()], ["负责人", "模块实施成员"])
        self.assertEqual(chapters.modules()["项目定义保持不变"]["假设上限 4"], 4)
        self.assertTrue(chapters.workflow(31)["按原请求找回"])
        self.assertEqual([v[0]["最新时刻"] for v in workbench.experiment("batch").values()], ["10:00", "10:05"])

    def test_packet_scope(self):
        items = reader_files(self.files)
        self.assertFalse(any(n.startswith("book/practice/") for n in items))
        self.assertEqual(set(lab.routes()), set(range(1,40)))
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            build(root, self.files)
            with ZipFile(root / NAME) as bundle:
                self.assertFalse(any("/book/" in n for n in bundle.namelist()))
                bundle.extractall(tmp)
            package = root / REVISION
            items = json.loads((package / "examples/manifest.json").read_text(encoding="utf-8"))["items"]
            self.assertNotIn("verify-all", [i["id"] for i in items])
            for item in items:
                self.assertTrue((package / item["path"]).exists(), item["id"])
                for wd, command in zip(item.get("working_dirs", ["."] * len(item["commands"])), item["commands"]):
                    if command[1].endswith(".py"):
                        self.assertTrue((package / wd / command[1]).is_file(), command)
            commands = ["verify", "guide 4", "take 01 first", "chapter 4 --draft first/Z1-V2.md"]
            commands += [f"chapter 4 --stage {stage}" for stage in ("02a", "02b1", "02b2", "试卷甲", "试卷乙", "all")]
            commands += [f"{action} {n}" for n in range(1, 40) for action in ("guide", "chapter")]
            commands += [f"{action} {n} --volume 02" for n in range(1, 15) for action in ("guide", "chapter")]
            commands += [f"case {case}" for case in lab.CASES]
            for cmd in commands:
                subprocess.run([sys.executable, "lab.py", *cmd.split()], cwd=root/REVISION,
                               check=True, stdout=subprocess.DEVNULL)

            for invalid in ("chapter 15 --volume 02", "chapter 4 --volume 02 --stage all"):
                result = subprocess.run([sys.executable, "lab.py", *invalid.split()], cwd=package,
                                        capture_output=True)
                self.assertEqual(result.returncode, 2)
            invoice = json.loads((package / "examples/lab/invoice.json").read_text(encoding="utf-8"))
            invoice["验收单"].append(dict(invoice["验收单"][0], 单号="验-17 ", 工作包="包乙"))
            (root / "bad.json").write_text(json.dumps(invoice), encoding="utf-8")
            result = subprocess.run([sys.executable, "lab.py", "case", "invoice", "--input", "../bad.json"],
                                    cwd=package, capture_output=True, text=True)
            self.assertEqual(result.returncode, 2)
            self.assertIn("单号", result.stderr)
            first = (package / "first/Z1-V2.md").read_text(encoding="utf-8")
            for pair in (("HT-A", "HT-B"), ("HT-B", "HT-A")):
                patch_text = "".join(f"依据合同 {ref}。" for ref in pair)
                (root / "copy.md").write_text(first.replace("依据合同 HT-A。", patch_text), encoding="utf-8")
                output = subprocess.check_output([sys.executable, "lab.py", "chapter", "4", "--draft", "../copy.md"],
                                                 cwd=package, text=True)
                data, _ = json.JSONDecoder().raw_decode(output)
                self.assertEqual(data["V2 练习副本"]["逐行核对"][0]["判断"], "待核")


if __name__ == "__main__":
    unittest.main(verbosity=2)
