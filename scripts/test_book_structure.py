"""Exercise the failure paths without touching an author's working copy."""
from __future__ import annotations

import json
from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "examples"))
import verify_all  # noqa: E402


class BookValidation(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        for name in ("book", "examples"):
            shutil.copytree(ROOT / name, self.root / name, ignore=shutil.ignore_patterns("__pycache__", "runs"))
        (self.root / "references").mkdir()
        for path in ("references/research-notes.md", "LICENSE", "requirements.txt", "先读我.md", "lab.py"):
            shutil.copy2(ROOT / path, self.root / path)
        for archive in ROOT.glob("OE-LAB-*.zip"):
            shutil.copy2(archive, self.root / archive.name)
        self.manifest = self.root / "book/manifest.json"
        self.book = json.loads(self.manifest.read_text(encoding="utf-8"))
        self.index = {i["id"]: i for i in self.book["items"]}
        context = patch.multiple(verify_all, ROOT=self.root, HERE=self.root / "examples")
        context.start()
        self.addCleanup(context.stop)

    def check(self):
        self.manifest.write_text(json.dumps(self.book, ensure_ascii=False), encoding="utf-8")
        return verify_all.check_book_files(reader=True)

    def test_clean_copy(self):
        result = self.check()
        self.assertEqual((result["chapters"], result["appendices"]), (39, 6))

    def test_missing_chapter(self):
        self.book["items"].remove(self.index["ch37"])
        with self.assertRaisesRegex(ValueError, "1 through 39"):
            self.check()

    def test_misplaced(self):
        self.index["ch39"]["part"] = 5
        with self.assertRaisesRegex(ValueError, "wrong part"):
            self.check()

    def test_missing_answer(self):
        src = self.root / "book" / self.index["appendix-d"]["path"]
        start, end = src.read_text(encoding="utf-8").split("### 第 39 章\n")
        src.write_text(start + "### 第 39 章\n" + end.replace("\n5. ", "\n", 1), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "answers in chapter 39"):
            self.check()

    def test_new_experiment_missing(self):
        (self.root / "examples/bids/lab.py").unlink()
        with self.assertRaisesRegex(ValueError, "input is missing"):
            self.check()

    def test_wrong_author(self):
        self.book["authors"].pop()
        with self.assertRaisesRegex(ValueError, "byline"):
            self.check()

    def test_missing_input(self):
        (self.root / "examples/03-formalization/ch13-sparql/first-query/list.rq").unlink()
        with self.assertRaisesRegex(ValueError, "input is missing"):
            self.check()

    def test_misplaced_back_matter(self):
        self.book["items"].insert(0, self.book["items"].pop())
        with self.assertRaisesRegex(ValueError, "Unexpected order"):
            self.check()

    def test_wrong_directory(self):
        self.change_example("working_dirs", 1, "examples")
        with self.assertRaisesRegex(ValueError, "input is missing"):
            self.check()

    def test_wrong_exit(self):
        self.change_example("exit_codes", 2, 0)
        with self.assertRaisesRegex(ValueError, "exit code"):
            self.check()

    def change_example(self, key, index, value):
        manifest = self.root / "examples/manifest.json"
        data = json.loads(manifest.read_text(encoding="utf-8"))
        next(i for i in data["items"] if i["id"] == "first-steps")[key][index] = value
        manifest.write_text(json.dumps(data), encoding="utf-8")


if __name__ == "__main__":
    unittest.main(verbosity=2)
