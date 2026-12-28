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
            commands += [f"chapter {n}" for n in range(1, 40)]
            commands += [f"case {case}" for case in lab.CASES]
            for cmd in commands:
                subprocess.run([sys.executable, "lab.py", *cmd.split()], cwd=root/REVISION,
                               check=True, stdout=subprocess.DEVNULL)


if __name__ == "__main__":
    unittest.main(verbosity=2)
