"""Verify the book and its chapter examples on synthetic data and public notices."""

from __future__ import annotations

import argparse
import ast
import json
import os
import re
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
HERE = Path(__file__).resolve().parent


def run(script: str, *args: str) -> str:
    return subprocess.check_output(
        [sys.executable, str(ROOT / script), *args],
        cwd=ROOT,
        text=True,
    )


def check_examples_manifest() -> dict:
    manifest = json.loads((HERE / "manifest.json").read_text(encoding="utf-8"))
    if manifest.get("schema_version") != 1:
        raise ValueError("Unsupported examples manifest schema")
    datasets = [item for item in manifest["items"] if item["kind"] != "verification"]
    for dataset in datasets:
        if type(dataset.get("synthetic")) is not bool:
            raise ValueError(f"Missing data provenance: {dataset['id']}")
        if not dataset["synthetic"] and not dataset.get("sources"):
            raise ValueError(f"Public example needs source links: {dataset['id']}")
    if manifest.get("synthetic_data_only") is not all(item["synthetic"] for item in datasets):
        raise ValueError("Manifest provenance disagrees with its datasets")
    ids = set()
    for item in manifest["items"]:
        if item["id"] in ids:
            raise ValueError(f"Duplicate example manifest ID: {item['id']}")
        ids.add(item["id"])
        if not (ROOT / item["path"]).exists():
            raise ValueError(f"Example manifest target is missing: {item['path']}")
        commands = item["commands"]
        directories = item.get("working_dirs", ["."] * len(commands))
        codes = item.get("exit_codes", [0] * len(commands))
        if not commands or len(directories) != len(commands) or len(codes) != len(commands):
            raise ValueError(f"Missing command metadata: {item['id']}")
        for command, directory, code in zip(commands, directories, codes):
            cwd = (ROOT / directory).resolve()
            if not cwd.is_dir() or not cwd.is_relative_to(ROOT):
                raise ValueError(f"Invalid example working directory: {directory}")
            if command[:3] == ["python", "-m", "rdflib.tools.sparqlquery"] and len(command) == 8 and command[4] == "-qf":
                inputs = [command[3], command[5]]
            elif command[:4] == ["python", "-m", "pyshacl", "-s"] and len(command) == 10:
                inputs = [command[4], command[-1]]
            elif command[:1] == ["python"] and len(command) >= 2 and command[1].endswith(".py"):
                inputs = [command[1]]
            else:
                raise ValueError(f"Invalid example command: {item['id']}")
            if code != int(command[:3] == ["python", "-m", "pyshacl"] and "-i" in command
                           and command[command.index("-i") + 1] == "rdfs" and command[-1] == "dates.ttl"):
                raise ValueError(f"Invalid expected exit code: {command}")
            for source in inputs:
                path = (cwd / source).resolve()
                if not path.is_relative_to(ROOT) or not path.is_file():
                    raise ValueError(f"Example command input is missing: {directory}/{source}")
    required = {"ch27-scope", "ch28-evidence", "ch29-delivery", "ch30-decision", "first-steps", "bids-practice", "bids-formal"}
    if not required.issubset(ids):
        raise ValueError(f"Missing exercise groups: {required - ids}")
    return {"example_groups": len(manifest["items"])}


def check_outline(manifest: dict) -> int:
    outline = (ROOT / "book" / "目录.md").read_text(encoding="utf-8")
    expected = []
    section_count = 0
    for group in range(10):
        members = [item for item in manifest["items"] if item["part"] == group]
        if group == 0:
            title = "卷首"
        elif group == 9:
            title = "卷末"
        else:
            title = manifest["parts"][group - 1]["title"]
            if group <= 7:
                title = f"第{'一二三四五六七'[group - 1]}篇　{title}"
                first, last = members[0]["number"], members[-1]["number"]
                question = rf"^## {re.escape(title)}\n\n第 {first}—{last} 章。[^\n]+？$"
                if not re.search(question, outline, re.MULTILINE):
                    raise ValueError(f"Missing chapter range or reading question for {title}")
        expected.append("## " + title)
        for item in members:
            path = item["path"]
            expected.append(f"### [{item['title']}]({path})")
            if item["kind"] not in {"chapter", "appendix"}:
                continue
            content = (ROOT / "book" / path).read_text(encoding="utf-8")
            headings = re.findall(r"^(#{2,3}) (([\dA-F]+(?:\.\d+){1,2})[ 　]+.+)$", content, re.MULTILINE)
            numbers = [number for _, _, number in headings]
            if len(numbers) != len(set(numbers)) or any(n.split(".")[0] != str(item["number"]) for n in numbers):
                raise ValueError(f"Duplicate or misplaced numbered heading in {path}")
            sections = [int(n.split(".")[1]) for level, _, n in headings if level == "##"]
            if sections != list(range(1, len(sections) + 1)):
                raise ValueError(f"Unexpected section order in {path}")
            for level, heading, number in headings:
                # GitHub removes the ideographic space and punctuation in these titles.
                anchor = re.sub(r"[^\w -]", "", heading.lower()).replace(" ", "-")
                indent = "  " if level == "###" else ""
                expected.append(f"{indent}- [{heading}]({path}#{anchor})")
            section_count += len(headings)
            if item["kind"] == "appendix" and item["number"] == "D":
                answers = re.findall(r"^### 第 (\d+) 章$", content, re.MULTILINE)
                index = content.split("### 第 1 章", 1)[0]
                links = re.findall(r"\[(\d+)\]\(#第-(\d+)-章\)", index)
                if answers != [str(n) for n in range(1, 40)] or links != [(n, n) for n in answers]:
                    raise ValueError("Appendix D chapter links and answer headings differ")
    actual = [line for line in outline.splitlines() if re.match(r"^## |^### |^\s*- ", line)]
    if actual != expected:
        for position, wanted in enumerate(expected):
            if position >= len(actual) or actual[position] != wanted:
                raise ValueError(f"Outline entry {position + 1} should be {wanted!r}")
        raise ValueError("Outline contains extra entries")
    return section_count


def check_numbering(chapters: dict, appendices: dict) -> dict:
    """Compare the printed counters, question lists and answers, including links back."""
    appendix = appendices["D"].read_text(encoding="utf-8")
    answers = re.split(r"^### 第 \d+ 章$", appendix.split("## D.2　")[0], flags=re.M)[1:]
    if len(answers) != len(chapters):
        raise ValueError("Incomplete answer headings")
    figures = tables = count = 0
    for number, path in {**chapters, **appendices}.items():
        content = path.read_text(encoding="utf-8")
        for label in ("图", "表"):
            captions = re.findall(rf"^{label} ([A-F\d]+)-(\d+)　.+$", content, re.M)
            if captions != [(str(number), str(i + 1)) for i in range(len(captions))]:
                raise ValueError(f"Unexpected {label} order in {path}")
            if label == "图":
                figures += len(captions)
                if len(captions) != len(re.findall(r"^!\[", content, re.M)):
                    raise ValueError(f"Missing image or caption in {path}")
            else:
                tables += len(captions)
        if number in chapters:
            question = content.partition("## 思考题")[2]
            q = re.findall(r"^(\d+)\. \S", question, re.M)
            a = re.findall(r"^(\d+)\. \S", answers[number - 1], re.M)
            if not q or q != a or q != [str(i+1) for i in range(len(q))]:
                raise ValueError(f"Different questions and answers in chapter {number}: {q} / {a}")
            if f"D-练习与综合实战参考答案.md#第-{number}-章" not in question or path.name + "#思考题" not in answers[number - 1]:
                raise ValueError(f"Missing two-way answer link for chapter {number}")
            count += len(q)
    return {"questions_and_answers": count, "figures": figures, "tables": tables}


def markdown_paths(reader: bool):
    # Do not count a generated packet twice, local work logs, or an installed environment.
    for base, dirs, files in os.walk(ROOT):
        path = Path(base)
        dirs[:] = [d for d in dirs if not d.startswith(".") and d not in {
            "dist", "site", "__pycache__", "node_modules", "分批试做", "投标试做", "venv",
        }]
        # The independently licensed volume is verified by check_practice.py.
        # Count only the files shipped in the main-book archive in the saved report.
        if reader and path == ROOT / "book":
            dirs[:] = [d for d in dirs if d != "practice"]
        if reader and path == ROOT:
            dirs[:] = [d for d in dirs if d in {"book", "examples", "references"}]
        for name in files:
            src = path / name
            if not name.endswith(".md"):
                continue
            if (not reader or src.relative_to(ROOT).parts[0] in {"book", "examples"}
                    or src.relative_to(ROOT).as_posix() in {"先读我.md", "references/research-notes.md"}):
                yield src


def check_book_files(reader: bool = False) -> dict:
    manifest = json.loads((ROOT / "book" / "manifest.json").read_text(encoding="utf-8"))
    if manifest.get("schema_version") != 1:
        raise ValueError("The book manifest must declare schema version 1")
    if manifest.get("authors") != ["袁梦伟", "马金龙"] or manifest.get("company") != "广州启明致远":
        raise ValueError("Unexpected author byline or company")
    expected_parts = {
        1: range(1, 5),
        2: range(5, 12),
        3: range(12, 18),
        4: range(18, 24),
        5: range(24, 30),
        6: range(30, 36),
        7: range(36, 40),
    }
    if [part["number"] for part in manifest["parts"]] != list(range(1, 9)):
        raise ValueError("Expected seven chapter parts followed by the appendices")
    examples = check_examples_manifest()
    chapters = {}
    appendices = {}
    item_ids = set()
    item_paths = set()
    for item in manifest["items"]:
        if item["id"] in item_ids or item["path"] in item_paths:
            raise ValueError(f"Duplicate book manifest ID or path: {item['id']}")
        item_ids.add(item["id"])
        item_paths.add(item["path"])
        path = ROOT / "book" / item["path"]
        if not path.is_file():
            raise ValueError(f"Manifest target is missing: {item['path']}")
        heading = path.read_text(encoding="utf-8").splitlines()[0].removeprefix("# ").strip()
        if heading != item["title"]:
            raise ValueError(f"Manifest title differs from H1: {item['path']}")
        if item["kind"] == "chapter":
            if item["number"] not in expected_parts.get(item["part"], ()):
                raise ValueError(f"Chapter is assigned to the wrong part: {item['id']}")
            if item["number"] in chapters:
                raise ValueError(f"Duplicate chapter number: {item['number']}")
            chapters[item["number"]] = path
        elif item["kind"] == "appendix":
            if item["part"] != 8:
                raise ValueError(f"Appendix is assigned to the wrong part: {item['id']}")
            if item["number"] in appendices:
                raise ValueError(f"Duplicate appendix letter: {item['number']}")
            appendices[item["number"]] = path
        elif (item["kind"], item["part"]) not in {("front", 0), ("back", 9)}:
            raise ValueError(f"Unexpected book section or part: {item['id']}")
    if list(chapters) != list(range(1, 40)):
        raise ValueError("The book manifest must define chapters 1 through 39 in order")
    if list(appendices) != list("ABCDEF"):
        raise ValueError("The book manifest must define appendices A through F in order")
    expected_ids = (["preface", "guide"] + [f"ch{n:02}" for n in chapters] +
                    [f"appendix-{n.lower()}" for n in appendices] + ["afterword"])
    if [item["id"] for item in manifest["items"]] != expected_ids:
        raise ValueError("Unexpected order of front matter, chapters, appendices or back matter")
    lesson_count = sum(len(re.findall(r"^## [0-9]+\.[0-9]+　", p.read_text(encoding="utf-8"), re.M))
                       for p in chapters.values())
    if lesson_count != 294:
        raise ValueError(f"Expected 294 numbered chapter sections, got {lesson_count}")
    outline_count = check_outline(manifest)
    counters = check_numbering(chapters, appendices)
    guide = (ROOT / "book" / manifest["items"][1]["path"]).read_text(encoding="utf-8")
    if re.findall(r"^表 (0-\d+)　", guide, re.M) != ["0-1"]:
        raise ValueError("Unexpected guide table number")
    counters["tables"] += 1
    bad_links = []
    markdown_files = sorted(markdown_paths(reader))
    for path in markdown_files:
        content = path.read_text(encoding="utf-8")
        for raw in re.findall(r"\[[^\]]+\]\(([^)]+)\)", content):
            local = raw.split("#", 1)[0]
            if local and not local.startswith(("http:", "https:", "mailto:")):
                if not (path.parent / local).exists():
                    bad_links.append(f"{path.relative_to(ROOT)} -> {raw}")
    if bad_links:
        raise ValueError("Broken local Markdown links: " + "; ".join(bad_links))
    for script in [*ROOT.glob("examples/**/*.py"), *ROOT.glob("scripts/*.py")]:
        ast.parse(script.read_text(encoding="utf-8"))
    for fixture in ROOT.glob("examples/**/*.json"):
        json.loads(fixture.read_text(encoding="utf-8"))
    return {
        "chapter_parts": len(expected_parts),
        "part_entries_including_appendices": len(manifest["parts"]),
        "chapters": len(chapters),
        "numbered_sections": lesson_count,
        "projects": sum(item["kind"] == "project" for item in manifest["items"]),
        "appendices": len(appendices),
        **examples,
        **counters,
        "outline_headings_checked": outline_count,
        "markdown_files_checked": len(markdown_files),
        "broken_local_links": 0,
    }


def public_tender_rows() -> list[dict]:
    from rdflib import Graph

    directory = HERE / "03-formalization" / "ch13-sparql" / "notice-versions"
    graph = Graph().parse(directory / "guangzhou.ttl", format="turtle")
    query = (directory / "as-of.rq").read_text(encoding="utf-8")
    return [{key: str(value) for key, value in row.asdict().items()} for row in graph.query(query)]


def course_room_answers() -> dict:
    from rdflib import Graph

    directory = HERE / "shared" / "course"
    graph = Graph().parse(directory / "course.ttl", format="turtle")
    query = (directory / "room.rq").read_text(encoding="utf-8")
    if query.count("c:S01") != 1:
        raise ValueError("Expected one session identifier in the appendix room query")
    answers = {}
    for session in ("S01", "S02", "S03"):
        result = graph.query(query.replace("c:S01", f"c:{session}"))
        if [str(name) for name in result.vars] != ["room"]:
            raise ValueError("The appendix query must return a room column")
        answers[session] = sorted(str(row.room) for row in result)
    return {"triples": len(graph), "rooms_by_session": answers}


def report() -> dict:
    book = check_book_files(reader=True)
    if not __debug__:
        raise ValueError("Run checks with assertions enabled")
    bids = run("examples/bids/lab.py", "all")
    replayed = [int(k) for k in re.findall(r"^第 (\d+) 章$", bids, re.M)]
    if replayed != [4, 9, *range(12, 31), *range(32, 40)]:
        raise ValueError("Incomplete progression through the two tenders")
    first_steps = json.loads(run("examples/03-formalization/check_first_steps.py", "--check"))
    runtime_scope = json.loads(run("examples/04-applications/ch20-runtime/check_scope.py", "--check", "--brief"))
    practice = json.loads(run("examples/06-practice/feedback/collect.py", "--check"))
    inference_inputs = json.loads(run("examples/03-formalization/ch12-owl/show_inference.py", "--compare-inputs"))
    run("examples/04-applications/ch20-runtime/check_read.py", "--check")
    runtime_replay = json.loads(run("examples/04-applications/ch20-runtime/replay.py", "all", "--check", "--brief"))
    application_lists = json.loads(run("examples/04-applications/ch21-patterns/check_lists.py", "--check"))
    architecture_export = json.loads(run("examples/05-engineering/ch21-architecture/check_export.py", "--check"))
    platform_receipts = json.loads(run("examples/05-engineering/ch23-platform/check_receipts.py", "--check"))
    pilot_measures = json.loads(run("examples/05-engineering/ch25-pilot/check_pilot.py", "--check"))
    platform_mapping = json.loads(run("examples/05-engineering/ch23-platform/check_fields.py", "--check"))
    cq02_sensitivity = json.loads(run("examples/shared/case/check_cq02_sensitivity.py", "--check"))
    cq04_scope = json.loads(run("examples/shared/case/check_cq04_scope.py", "--check"))
    cq05_type = json.loads(run("examples/shared/case/check_cq05_type.py", "--check"))
    cq02_explanation = json.loads(
        run("examples/shared/case/answer_baseline.py", "--explain-cq02", "--check")
    )
    cq_explanations = json.loads(
        run("examples/shared/case/answer_baseline.py", "--explain-all", "--check")
    )
    baseline_answers = json.loads(run("examples/shared/case/answer_baseline.py"))
    expected_answers = json.loads(
        (ROOT / "examples/shared/case/expected-answers.json").read_text(encoding="utf-8")
    )
    questions = cq_explanations["questions"]
    if (
        cq_explanations["synthetic"] is not True
        or cq_explanations["source_sha256"] != cq02_explanation["source_sha256"]
        or list(questions) != ["CQ-01", "CQ-02", "CQ-03", "CQ-04", "CQ-05"]
        or baseline_answers != expected_answers
        or {key: questions[question]["answer"] for question, key in (
            ("CQ-01", "CQ-01_project_assets"),
            ("CQ-02", "CQ-02_effective_procedures"),
            ("CQ-03", "CQ-03_open_work_orders"),
            ("CQ-04", "CQ-04_recorded_procedures_for_EQ-18"),
            ("CQ-05", "CQ-05_component_events"),
        )} != expected_answers
        or questions["CQ-02"] != cq02_explanation
        or [row["source_ref"] for row in questions["CQ-01"]["rows"]]
        != ["records.json#/assets/0", "records.json#/assets/1"]
        or [(row["work_order_id"], row["selected"]) for row in questions["CQ-03"]["rows"]]
        != [("WO-04", True), ("WO-05", False)]
        or questions["CQ-03"]["rows"][1]["exclusion_reasons"] != ["status_is_open=false"]
        or any(row["selected"] for row in questions["CQ-04"]["rows"])
        or questions["CQ-04"]["unused_for_selection"] != ["status", "effective_from", "effective_until"]
        or [(row["event_id"], row["selected"]) for row in questions["CQ-05"]["rows"]]
        != [("EVT-04", True)]
        or questions["CQ-05"]["required_event_type"] != "component_replacement"
        or questions["CQ-05"]["rows"][0]["checks"]["type_is_component_replacement"] is not True
    ):
        raise ValueError("Five-question evidence and decision report differs")
    if (
        cq05_type["original_answers"] != {"json": ["EVT-04"], "sparql": ["EVT-04"]}
        or cq05_type["type_changed_in_memory"]["answers"] != {"json": [], "sparql": []}
        or cq05_type["saved_inputs_changed"] is not False
    ):
        raise ValueError("CQ-05 type-only contrast differs")
    if (
        [item["case"] for item in cq04_scope["cases"]]
        != ["baseline", "draft", "approved_future", "approved_current"]
        or [item["answers"]["cq04_recorded_target"]["json"] for item in cq04_scope["cases"]]
        != [[], ["PROC-18@r1"], ["PROC-18@r1"], ["PROC-18@r1"]]
        or [item["answers"]["cq02_approved_effective_EQ-18"]["json"] for item in cq04_scope["cases"]]
        != [[], [], [], ["PROC-18@r1"]]
        or cq04_scope["saved_inputs_changed"] is not False
    ):
        raise ValueError("CQ-04 recorded-target / effective-revision contrast differs")
    if (
        cq02_explanation["synthetic"] is not True
        or cq02_explanation["asset_id"] != "EQ-17"
        or cq02_explanation["on_date"] != "2026-03-05"
        or cq02_explanation["unused_for_selection"] != ["approved_at"]
        or cq02_explanation["answer"] != baseline_answers["CQ-02_effective_procedures"]
        or [
            (row["revision_id"], row["selected"], row["exclusion_reasons"])
            for row in cq02_explanation["rows"]
        ]
        != [
            ("PROC-07@r1", False, ["effective_until_reached"]),
            ("PROC-07@r2", True, []),
            ("PROC-07@r3", False, ["status_not_approved", "effective_from_missing"]),
        ]
    ):
        raise ValueError("CQ-02 source and exclusion explanation differs")
    if (
        cq02_sensitivity["actual_answers"] != {
            "original_EQ-17": ["PROC-07@r2"],
            "earlier_date_EQ-17": ["PROC-07@r1"],
            "other_asset_EQ-18": [],
            "r2_draft_in_memory_EQ-17": [],
        }
        or cq02_sensitivity["fixed_r2_answer_passes"] != {
            "original_EQ-17": True,
            "earlier_date_EQ-17": False,
            "other_asset_EQ-18": False,
            "r2_draft_in_memory_EQ-17": False,
        }
        or cq02_sensitivity["fixed_empty_answer_passes"] != {
            "original_EQ-17": False,
            "earlier_date_EQ-17": False,
            "other_asset_EQ-18": True,
            "r2_draft_in_memory_EQ-17": True,
        }
        or cq02_sensitivity["earlier_question_on"] != "2026-02-28"
        or cq02_sensitivity["saved_snapshot_changed"] is not False
    ):
        raise ValueError("CQ-02 positive/negative input contrast differs")
    revision_dates = json.loads(run("examples/shared/case/check_revision_dates.py", "--check"))
    core = json.loads(run("examples/01-foundations/ch02-core/check.py", "--check"))
    scope = json.loads(run("examples/01-foundations/ch03-scope/check.py", "--check"))
    lifecycle = json.loads(run("examples/01-foundations/ch04-lifecycle/check.py", "--check"))
    ch04_catalog = json.loads(run("examples/01-foundations/ch04-lifecycle/catalog.py", "--check"))
    ch05_terms = json.loads(run("examples/02-modeling/ch05-terms/check.py", "--check"))
    vocabulary = json.loads(run("examples/02-modeling/ch05-terms/vocabulary.py", "--check"))
    modeling_chapters = {
        f"ch{n:02}": json.loads(run(f"examples/02-modeling/ch{n:02}/check.py", "--check"))
        for n in range(6, 11)
    }
    temporal_baseline = json.loads(run("examples/shared/case/temporal_baseline.py"))
    if temporal_baseline != {
        "2026-02-28": ["PROC-07@r1"],
        "2026-03-01": ["PROC-07@r2"],
        "2026-03-05": ["PROC-07@r2"],
    }:
        raise ValueError("The effective-time boundary-day exercise differs")
    two_time = json.loads(run("examples/shared/case/bitemporal_revisions.py", "--check"))
    expected_two_time = [
        ("2026-03-05", "2026-03-05", ["PROC-07@r2"]),
        ("2026-03-05", "2026-03-06", []),
        ("2026-03-02", "2026-03-06", ["PROC-07@r2"]),
        ("2026-03-03", "2026-03-06", []),
        ("2026-03-05", "2026-02-28", []),
    ]
    if (
        two_time["recorded_versions"] != 2
        or two_time["main_snapshot_date"] != "2026-03-05"
        or two_time["changed_business_field"] != "effective_until"
        or two_time["approval_status_unchanged"] is not True
        or two_time["approval_withdrawal_simulated"] is not False
        or [
            (item["business_on"], item["known_on"], item["applicable_revisions"])
            for item in two_time["answers"]
        ] != expected_two_time
    ):
        raise ValueError("The two-time correction exercise differs")
    rule_version = json.loads(run("examples/shared/case/rule_version_contrast.py", "--check"))
    if (
        [(row["id"], row["by_event_date"]["rule_version"],
          row["by_evaluation_date"]["rule_version"], row["versions_differ"])
         for row in rule_version["cases"]] != [
            ("EVT-LATE-01", "R-REVIEW-EXAMPLE@v1", "R-REVIEW-EXAMPLE@v2", True),
            ("EVT-BOUNDARY-01", "R-REVIEW-EXAMPLE@v2", "R-REVIEW-EXAMPLE@v2", False),
        ]
        or rule_version["selection_policy_approved"] is not False
        or rule_version["source_or_identity_verified"] is not False
        or rule_version["action_executed"] is not False
    ):
        raise ValueError("The rule-version date contrast differs")
    review_time = json.loads(run("examples/shared/maintenance-review/check_review_timeline.py", "--check"))
    if (
        review_time["candidate_ingestion_time_recorded"] is not False
        or review_time["database_system_time_recorded"] is not False
        or review_time["review_decision_time_recorded"] is not True
        or review_time["source_reported_effective_from"] != "2026-03-01"
        or review_time["source_reported_approved_on"] != "2026-02-27"
        or [row["CQ-02_answer"] for row in review_time["observations"]] != [
            [], [], [], ["PROC-07@r2"], ["PROC-07@r2"]
        ]
        or [row["approvedAt_claim_published"] for row in review_time["observations"]] != [
            False, False, False, False, True
        ]
    ):
        raise ValueError("Review-decision / query-eligibility timeline differs")
    ontology = run("examples/03-formalization/verify_all.py")
    required = (
        "JSON baseline: 5/5",
        "Five local modules match ontology.ttl: 109 triples",
        "RDF mapping matches JSON: 64 triples",
        "SPARQL queries: 5/5",
        "CQ-01 identity projection: same local ID hides two node IRIs; DISTINCT hides the repeated row",
        "CQ-02 parameters: fixed query ignores new inputs; bound query follows asset and date",
        "CQ-02 endpoints: two dates can leave one answer or duplicate it; temporary maxCount detects both",
        "Snapshot context: changed source date leaves graph and fixed query unchanged",
        "OWL-RL entailments: 2/2",
        "Retraction/materialization: stale inverse persists; clean rebuild follows current supports",
        "Relation path: component is found by query; false direct edge changes its type and CQ-01",
        "Negative assertion contrast: missing, rejected, explicit, and same-pair cases differ",
        "CQ/model contrast: instance answers stay 5/5; Asset entailment disappears",
        "Qualified applicability: direct dates mispair; relation records select correctly",
        "Class mapping strength: subclass is one-way; equivalence also types review as maintenance",
        "Separate witnesses: split processes satisfy the demo OWL class, not a shared witness",
        "SKOS topic path finds both resources; OWL subclass types only the revision",
        "Local OWL import closure: 3 documents; missing import rejected",
        "Local OWL import lock: 3 documents; same-version content drift rejected",
        "SHACL scenarios: 4/4",
        "SHACL status scope: open and closed orders without targets both fail",
        "SHACL conditional policy: six isolated status and target cases match",
        "Functional-property contrast: OWL entails sameAs; raw SHACL flags two values",
        "SHACL subclass paths: data-graph edges apply without pre-inference",
        "SHACL inference-mode contrast: no inference rejects; RDFS inference passes",
        "Disjointness contrast: only wrong target plus temporary axiom reports a conflict",
    )
    ontology_lines = set(ontology.splitlines())
    if any(line not in ontology_lines for line in required):
        raise ValueError("Ontology integration output differs from the expected teaching case")
    ingest = run("examples/04-applications/ch16-ingest/verify_ingest.py", "--check")
    reviewed_ids = ["CL-002", "CL-003", "CL-005", "CL-006", "CL-007", "CL-008", "CL-009", "CL-010", "CL-011"]
    current_line = next((line for line in ingest.splitlines() if line.startswith("current: ")), None)
    if current_line != "current: " + ", ".join(reviewed_ids):
        raise ValueError("Current reviewed claims differ")
    locator_bounds = json.loads(run("examples/04-applications/ch16-ingest/check_locator_bounds.py", "--check"))
    if (
        locator_bounds["synthetic"] is not True
        or locator_bounds["baseline_valid"] is not True
        or locator_bounds["valid_locators"]["CL-002"] != {"row": 2}
        or locator_bounds["valid_locators"]["CL-007"]["line"] != 6
        or locator_bounds["negative_index_alias_if_unchecked"] != {"csv_row_1": -1, "text_line_0": -1}
        or [item["case"] for item in locator_bounds["invalid_locators_rejected"]] != [
            "csv_header_row", "csv_zero_row", "csv_past_last_row", "csv_boolean_row",
            "text_zero_line", "text_negative_line", "text_past_last_line", "text_boolean_line",
        ]
        or locator_bounds["saved_inputs_changed"] is not False
    ):
        raise ValueError("Source locator bounds differ")
    review_suffix = json.loads(run("examples/04-applications/ch16-ingest/check_review_suffix.py", "--check"))
    if (
        review_suffix["synthetic"] is not True
        or review_suffix["baseline_current_approved_claim_ids"] != reviewed_ids
        or review_suffix["valid_future_retraction_states"] != {
            "current": "approved", "after_retraction": "retracted"
        }
        or [item["case"] for item in review_suffix["invalid_future_suffixes_rejected_at_current_snapshot"]]
        != ["reapprove_after_retraction", "out_of_order", "missing_reviewer"]
        or review_suffix["saved_inputs_changed"] is not False
    ):
        raise ValueError("Review suffix integrity differs")
    source_polarity = json.loads(run("examples/04-applications/ch16-ingest/check_negated_source.py", "--check"))
    if (
        source_polarity["synthetic"] is not True
        or source_polarity["positive_source"] != {
            "source_line": "适用设备：EQ-18。",
            "source_anchor_check_passed": True,
            "preloaded_review_state": "approved",
            "positive_triple_published": True,
            "published_triple_count": 1,
        }
        or source_polarity["negated_source"] != {
            "source_line": "不适用设备：EQ-18。",
            "source_anchor_check_passed": True,
            "preloaded_review_state": "approved",
            "positive_triple_published": True,
            "published_triple_count": 1,
        }
        or source_polarity["both_published_with_preloaded_approval"] is not True
        or source_polarity["semantic_review_performed_by_script"] is not False
        or source_polarity["main_case_unchanged"] is not True
    ):
        raise ValueError("Negated source must not be mistaken for a validated positive claim")
    sqlite_mapping = json.loads(run("examples/04-applications/ch16-ingest/sqlite_mapping.py"))
    if (
        sqlite_mapping["source_rows"] != 2
        or len(sqlite_mapping["mapped_claims"]) != 2
        or sqlite_mapping["current_published_target"] != "EQ-17"
    ):
        raise ValueError("SQLite snapshot mapping differs")
    provenance = json.loads(run("examples/04-applications/ch16-ingest/prov_projection.py", "--check"))
    if (
        provenance["candidate_statements"] != 11
        or provenance["historically_published"] != 10
        or provenance["currently_published"] != 9
        or provenance["retracted_publications"] != 1
    ):
        raise ValueError("Provenance projection differs from the review ledger")
    identity = json.loads(run("examples/04-applications/ch16-ingest/identity_reconciliation.py", "--check"))
    if (
        identity["same_name_candidates"] != ["PUMP-A-17", "PUMP-A-99"]
        or identity["without_link"]["WO-04_targets_after_owlrl"] != ["EQ-17"]
        or identity["reviewed_link"]["WO-04_targets_after_owlrl"] != ["EQ-17", "PUMP-A-17"]
        or identity["false_link_counterfactual"]["WO-04_targets_after_owlrl"] != ["EQ-17", "PUMP-A-99"]
        or identity["false_link_counterfactual"]["PRJ-99_assets_after_owlrl"] != ["EQ-17", "PUMP-A-99"]
        or identity["source_record_vs_equipment"]["source_location"] != "examples/shared/case/records.json#/assets/0"
        or identity["source_record_vs_equipment"]["without_sameAs"]["WO-04_targets_after_owlrl"] != ["EQ-17"]
        or identity["source_record_vs_equipment"]["without_sameAs"]["EQ-17_is_source_record_after_owlrl"] is not False
        or identity["source_record_vs_equipment"]["false_sameAs_counterfactual"]["WO-04_targets_after_owlrl"] != ["ASSET-ROW-17", "EQ-17"]
        or identity["source_record_vs_equipment"]["false_sameAs_counterfactual"]["EQ-17_is_source_record_after_owlrl"] is not True
    ):
        raise ValueError("Cross-system identity counterexample differs")
    measurement = json.loads(run("examples/shared/case/measurement_semantics.py", "--check"))
    measurement_values = {item["id"]: item for item in measurement["normalized_to_pascal"]}
    measurement_pairs = {item["pair"][1]: item for item in measurement["comparisons"]}
    if (
        measurement["synthetic"] is not True
        or measurement["same_record_identity_proven"] is not False
        or measurement_values["READ-MPA"]["pascals"] != "2500000"
        or measurement_values["READ-KPA"]["pascals"] != "2500000"
        or measurement_values["READ-MPA"]["observed_utc"] != "2026-03-05T01:00:00Z"
        or measurement_values["READ-KPA"]["observed_utc"] != "2026-03-05T01:00:00Z"
        or measurement_values["READ-NO-UNIT"]["status"] != "missing_or_unrecognized_unit"
        or measurement_pairs["READ-KPA"]["same_reading_candidate"] is not True
        or any(measurement_pairs[item]["same_reading_candidate"] for item in ("DESIGN-MPA", "READ-LATER", "READ-NO-UNIT"))
    ):
        raise ValueError("Measurement context comparison differs")
    reviewed_relation = json.loads(
        run("examples/04-applications/ch17-services/check_reviewed_relational_view.py", "--check")
    )
    if (
        [(row["source_version"], row["asset_id"]) for row in reviewed_relation["raw_source_rows"]]
        != [("WO-SOURCE-v1", "EQ-18"), ("WO-SOURCE-v2", "EQ-17")]
        or reviewed_relation["unfiltered_view_targets"] != ["EQ-18", "EQ-17"]
        or [row["claim_id"] for row in reviewed_relation["snapshots"]["early"]["rows"]] != ["CL-001"]
        or reviewed_relation["snapshots"]["gap_after_retraction"]["rows"] != []
        or [row["claim_id"] for row in reviewed_relation["snapshots"]["current"]["rows"]] != ["CL-002"]
        or reviewed_relation["published_current_targets"] != ["EQ-17"]
        or reviewed_relation["sqlite_view_tested"] is not True
        or any(reviewed_relation[key] for key in (
            "ontop_tested", "r2rml_tested", "external_database_tested",
            "cache_permissions_and_transactions_tested",
        ))
    ):
        raise ValueError("As-of reviewed SQLite relation differs from the audited snapshots")
    run("examples/04-applications/ch17-services/check_pages_and_writes.py", "--check")
    dataset_scope = json.loads(run("examples/04-applications/ch17-services/dataset_scope.py", "--check"))
    if (
        dataset_scope["default_targets"] != []
        or dataset_scope["current_targets"] != ["EQ-17"]
        or dataset_scope["all_graph_matches"] != [
            {"graph": "graph/accepted-current", "asset": "EQ-17"},
            {"graph": "graph/accepted-early", "asset": "EQ-18"},
        ]
        or dataset_scope["old_business_triple_in_provenance"] is not False
        or dataset_scope["validation_scopes"] != {
            "empty_default": {"conforms": True, "focus_nodes": [], "violation_count": 0},
            "accepted_current": {"conforms": True, "focus_nodes": ["WO-04"], "violation_count": 0},
            "all_named_union": {"conforms": False, "focus_nodes": ["WO-04"], "violation_count": 1},
        }
        or dataset_scope["shacl_server_tested"] is not False
        or dataset_scope["permissions_tested"] is not False
    ):
        raise ValueError("Named-graph query scope differs from the reviewed snapshots")
    validation_gate = json.loads(run("examples/04-applications/ch17-services/validation_gate.py", "--check"))
    if (
        validation_gate["baseline"]["conforms"] is not True
        or validation_gate["write_then_check"]["validation"] != {
            "conforms": False,
            "violation_count": 1,
            "focus_nodes": ["WO-BAD-TYPE"],
        }
        or validation_gate["write_then_check"]["bad_record_remains"] is not True
        or validation_gate["check_then_publish_bad"]["bad_record_published"] is not False
        or validation_gate["check_then_publish_bad"]["current_unchanged_after_rejection"] is not True
        or validation_gate["check_then_publish_repaired"]["validation"]["conforms"] is not True
        or validation_gate["check_then_publish_repaired"]["good_record_published"] is not True
        or validation_gate["interleaved_writes"] != {
            "candidate_A_validation": {"conforms": True, "violation_count": 0, "focus_nodes": []},
            "candidate_B_validation": {"conforms": True, "violation_count": 0, "focus_nodes": []},
            "blind_merge_targets": ["EQ-17", "EQ-18"],
            "blind_merge_validation": {"conforms": False, "violation_count": 1, "focus_nodes": ["WO-RACE"]},
            "real_threads_tested": False,
        }
        or any(validation_gate[key] for key in (
            "persistent_transaction_tested",
            "concurrent_writes_tested",
            "server_endpoint_tested",
        ))
    ):
        raise ValueError("The in-memory validation and publication order differs")
    revision_conflict = json.loads(run("examples/03-formalization/ch13-sparql/check_revision_conflict.py", "--check"))
    if (
        revision_conflict["baseline"]["candidates"] != ["PROC-07@r2"]
        or revision_conflict["overlap_counterfactual"]["candidates"] != ["PROC-07@r2", "PROC-07@r4"]
        or revision_conflict["baseline"]["shacl_conforms"] is not True
        or revision_conflict["overlap_counterfactual"]["shacl_conforms"] is not True
        or revision_conflict["baseline"]["interval_overlap_pairs"] != []
        or revision_conflict["overlap_counterfactual"]["interval_overlap_pairs"] != [{
            "document_id": "PROC-07",
            "asset_id": "EQ-17",
            "first_id": "PROC-07@r2",
            "second_id": "PROC-07@r4",
        }]
        or any(revision_conflict["scope_controls"].values())
        or revision_conflict["overlap_counterfactual"]["answer_policy"] != {
            "status": "conflict_requires_review",
            "selected": None,
        }
    ):
        raise ValueError("Overlapping approved revisions should remain an unresolved conflict")
    endpoint_values = json.loads(run("examples/03-formalization/ch13-sparql/check_cq02_endpoint_multivalue.py", "--check"))
    if (
        endpoint_values["main_files_changed"] is not False
        or endpoint_values["candidate_policy_approved"] is not False
        or [row["raw_cq02_answers"] for row in endpoint_values["cases"]]
        != [["PROC-07@r2"], ["PROC-07@r2"], ["PROC-07@r2", "PROC-07@r2"]]
        or [row["temporary_max_count_shape"]["conforms"] for row in endpoint_values["cases"]]
        != [True, False, False]
    ):
        raise ValueError("CQ-02 endpoint cardinality counterexample differs")
    retrieval = json.loads(run("examples/04-applications/ch18-rag/evaluate.py", "--check"))
    graph_projection = json.loads(run("examples/04-applications/ch18-rag/check_graph_projection.py", "--check"))
    generation_plan = json.loads(run("examples/04-applications/ch18-rag/generation_trial.py", "--check"))
    query_ref = json.loads(run("examples/04-applications/ch18-rag/check_query_evidence_ref.py", "--check"))
    link_errors = json.loads(run("examples/04-applications/ch18-rag/check_link_errors.py", "--check"))
    access_scope = json.loads(run("examples/04-applications/ch18-rag/check_access_scope.py", "--check"))
    index_freshness = json.loads(run("examples/04-applications/ch18-rag/check_index_freshness.py", "--check"))
    citations = json.loads(run("examples/04-applications/ch18-rag/check_citations.py", "--check"))
    run("examples/04-applications/ch19-agent/check_read_and_write.py", "--check")
    actions = json.loads(run("examples/04-applications/ch19-agent/simulate.py", "--check"))
    unknown_outcome = json.loads(run("examples/04-applications/ch19-agent/check_unknown_outcome.py", "--check"))
    terms = json.loads(run("examples/03-formalization/ch15-quality/check_quality.py", "--check"))
    impact = json.loads(run("examples/05-engineering/ch22-governance/change_impact.py", "--check"))
    revision_contract = json.loads(run("examples/05-engineering/ch22-governance/check_revision_contract.py", "--check"))
    class_migration = json.loads(run("examples/05-engineering/ch22-governance/class_migration.py", "--check"))
    if retrieval["summary"]["structured_evidence_hits"] != 4:
        raise ValueError("Structured retrieval evidence differs")
    if (
        retrieval["summary"]["text_evidence_hits"] != 3
        or retrieval["summary"]["text_exact_weighted_evidence_hits"] != 4
        or retrieval["summary"]["empty_question_text_exact_weighted_returns_chunks"] != 1
        or next(item for item in retrieval["results"] if item["key"] == "CQ-02_effective_procedures")["text_exact_weighted_top1"] != ["K03"]
    ):
        raise ValueError("Lexical ranking sensitivity example differs")
    if (
        [row["source"] for row in graph_projection["teaching_edge_projection"] if row["target"] == "EQ-17"]
        != ["PROC-07@r1", "PROC-07@r2", "PROC-07@r3"]
        or graph_projection["baseline"]["cq02_answer"] != ["PROC-07@r2"]
        or graph_projection["postpone_r2_start"]["same_edge_projection"] is not True
        or graph_projection["postpone_r2_start"]["cq02_answer"] != []
        or graph_projection["make_r2_draft"]["same_edge_projection"] is not True
        or graph_projection["make_r2_draft"]["cq02_answer"] != []
        or graph_projection["real_graph_index_or_model_run"] is not False
    ):
        raise ValueError("Graph edge projection loss example differs")
    if (
        generation_plan["status"] != "prompt_plan_checked_no_model_called"
        or generation_plan["question_count"] != 5
        or generation_plan["job_count"] != 10
        or generation_plan["cq02_text_refs"] != ["K09"]
        or generation_plan["cq02_structured_refs"] != ["Q", "K03"]
        or generation_plan["cq04_structured_rows"] != []
    ):
        raise ValueError("Optional model generation prompt plan differs")
    if (
        query_ref["model_called"] is not False
        or query_ref["query_rows"] != []
        or query_ref["supplied_chunk_ids"] != []
        or [case["mechanical_check"]["pointer_valid"] for case in query_ref["cases"]]
        != [True, True, False]
        or any(case["mechanical_check"]["semantic_support_checked"] for case in query_ref["cases"])
    ):
        raise ValueError("Q-pointer / empty-query support counterexample differs")
    if (
        link_errors["graph_answer_unchanged"] != ["PROC-07@r2"]
        or link_errors["baseline"]["structured_top1"] != ["K03"]
        or link_errors["missing_link"]["structured_top1"] != []
        or link_errors["false_link"]["structured_top1"] != ["K09"]
    ):
        raise ValueError("Chunk-entity link counterfactual differs")
    if (
        access_scope["A"]["filter_after_top1"] != []
        or access_scope["A"]["filter_before_top1"] != ["K03"]
        or access_scope["A"]["authorized_structured_top1"] != ["K03"]
        or access_scope["B"]["unsafe_unscoped_graph_answer_for_internal_comparison"] != ["PROC-07@r2"]
        or access_scope["B"]["authorized_graph_answer"] != []
        or access_scope["B"]["authorized_structured_top1"] != []
        or access_scope["revocation_without_acl_sync"]["source_can_read_revoked_chunk"] is not False
        or access_scope["revocation_without_acl_sync"]["stale_index_acl_still_allows_chunk"] is not True
        or access_scope["revocation_without_acl_sync"]["stale_index_top1_for_internal_comparison"] != ["K03"]
        or access_scope["revocation_without_acl_sync"]["current_source_scope_top1"] != []
        or access_scope["revocation_without_acl_sync"]["acl_sync_performed"] is not False
        or any(access_scope[key] for key in ("authentication_tested", "source_acl_sync_tested", "real_graph_permission_tested"))
    ):
        raise ValueError("Teaching visibility-scope comparison differs")
    if (
        index_freshness["baseline"]["graph_answer"] != ["PROC-07@r2"]
        or index_freshness["k03_required_claim_ids"] != ["CL-003", "CL-005", "CL-006"]
        or index_freshness["after_review_retraction"]["graph_answer"] != []
        or index_freshness["after_review_retraction"]["unchanged_index_exact_weighted_text_top1"] != ["K03"]
        or index_freshness["after_review_retraction"]["missing_k03_dependencies"] != ["CL-003"]
        or index_freshness["after_review_retraction"]["k03_eligible_for_current_answer"] != []
        or index_freshness["baseline"]["k03_text_sha256"] != index_freshness["after_review_retraction"]["k03_text_sha256"]
        or index_freshness["approval_date_only_retraction"]["retracted_claim_id"] != "CL-007"
        or index_freshness["approval_date_only_retraction"]["approval_date_claim_published"] is not False
        or index_freshness["approval_date_only_retraction"]["graph_answer"] != ["PROC-07@r2"]
        or index_freshness["approval_date_only_retraction"]["structured_top1"] != ["K03"]
        or index_freshness["approval_date_only_retraction"]["missing_k03_dependencies"] != []
        or index_freshness["approval_date_only_retraction"]["k03_eligible_for_current_answer"] != ["K03"]
    ):
        raise ValueError("Fine-grained review dependency / stale-text counterfactual differs")
    if citations["counts"] != {
        "valid_pointer_only": 6,
        "missing_id": 1,
        "changed_text": 1,
        "marked_not_current": 1,
    }:
        raise ValueError("Citation pointer scenarios differ")
    overlap_action = next(
        (entry for entry in actions["audit"] if entry["scenario"] == "overlapping_current_revisions"),
        None,
    )
    approved_action = next(
        (entry for entry in actions["audit"] if entry["scenario"] == "approved_action"),
        None,
    )
    retracted_before_action = next(
        (entry for entry in actions["audit"] if entry["scenario"] == "source_retracted_before_action"),
        None,
    )
    retry_after_retraction = next(
        (entry for entry in actions["audit"] if entry["scenario"] == "retry_after_source_retraction"),
        None,
    )
    retry_same_request = next(
        (entry for entry in actions["audit"] if entry["scenario"] == "retry_same_request"),
        None,
    )
    if (
        len(actions["audit"]) != 12
        or len(actions["final_state"]["review_tasks"]) != 1
        or overlap_action is None
        or approved_action is None
        or retracted_before_action is None
        or retry_after_retraction is None
        or retry_same_request is None
        or overlap_action["outcome"] != "ambiguous_revision"
        or overlap_action["tasks_after"] != 0
        or overlap_action["proposal_digest"] != approved_action["proposal_digest"]
        or retracted_before_action["outcome"] != "insufficient_evidence"
        or retracted_before_action["tasks_after"] != 0
        or retracted_before_action["proposal_digest"] != approved_action["proposal_digest"]
        or retry_after_retraction["outcome"] != "idempotent_replay"
        or retry_after_retraction["tasks_after"] != 1
        or retry_after_retraction["proposal_digest"] != approved_action["proposal_digest"]
        or approved_action["task_id"] != "TASK-REV-001"
        or retry_same_request["outcome"] != "idempotent_replay"
        or retry_same_request["task_id"] != approved_action["task_id"]
        or retry_after_retraction["task_id"] != approved_action["task_id"]
        or any(
            entry["task_id"] is not None
            for entry in actions["audit"]
            if entry["outcome"] not in {"applied", "idempotent_replay"}
        )
        or actions["source_retraction_counterfactual"]["current_revision_in_unchanged_case_records"] != ["PROC-07@r2"]
    ):
        raise ValueError("Action simulation differs")
    if (
        unknown_outcome["synthetic"] is not True
        or unknown_outcome["external_service_contacted"] is not False
        or unknown_outcome["main_action_preconditions_rechecked"] is not False
        or [row["caller_result"]["outcome"] for row in unknown_outcome["indistinguishable_to_caller"]]
        != ["no_response", "no_response"]
        or [row["test_harness_task_count"] for row in unknown_outcome["indistinguishable_to_caller"]]
        != [0, 1]
        or unknown_outcome["blind_retry_without_service_contract"]["test_harness_task_ids"]
        != ["TASK-EXT-001", "TASK-EXT-002"]
        or unknown_outcome["pause_without_service_contract"]["retry_sent"] is not False
        or unknown_outcome["pause_without_service_contract"]["caller_knows_commit_state"] is not False
        or unknown_outcome["service_contract_with_stable_key"]["retry_result"]
        != {"outcome": "replayed_result", "task_id": "TASK-EXT-001"}
        or unknown_outcome["service_contract_with_stable_key"]["changed_payload_result"]
        != {"outcome": "parameter_conflict", "task_id": None}
        or unknown_outcome["service_contract_with_stable_key"]["test_harness_task_ids"]
        != ["TASK-EXT-001"]
    ):
        raise ValueError("Lost acknowledgement / retry contrast differs")
    pipeline = json.loads(run("examples/shared/maintenance-review/run_pipeline.py", "--check"))
    post_approval_retraction = pipeline["after_approval_before_action_retraction"]
    date_claim_retraction = pipeline["document_date_claim_retraction"]
    authored_end_date = pipeline["authored_end_date_counterfactual"]
    if (
        pipeline["reviewed_claim_ids"] != reviewed_ids
        or pipeline["proposal_replayed_at"] != "2026-03-05T09:25:00+00:00"
        or pipeline["approval_issued_at"] != "2026-03-05T09:30:00Z"
        or len(pipeline["review_ledger_content_sha256"]) != 64
        or not pipeline["reviewed_view_shacl_conforms"]
        or pipeline["cq02_answer"] != ["PROC-07@r2"]
        or pipeline["selected_teaching_chunk"] != "K03"
        or pipeline["simulated_action"]["outcome"] != "applied"
        or pipeline["without_applicability_claim"]["cq02_answer"] != []
        or pipeline["without_applicability_claim"]["shacl_conforms"] is not True
        or pipeline["without_work_order_target_claim"]["cq03_answer"] != []
        or pipeline["without_revision_status_claim"]["cq02_answer"] != []
        or pipeline["without_effective_start_claim"] != {
            "cq02_answer": [],
            "shacl_conforms": False,
            "shacl_violations": [{
                "focus_node": "PROC-07@r2",
                "path": "effectiveFrom",
                "constraint": "MinCountConstraintComponent",
            }],
        }
        or pipeline["without_event_type_claim"]["cq05_answer"] != []
        or pipeline["without_event_evidence_in_proposal"] != {"action": "insufficient_evidence", "tasks_after": 0}
        or post_approval_retraction["claim_id"] != "CL-003"
        or post_approval_retraction["retracted_at"] != "2026-03-05T09:45:00Z"
        or post_approval_retraction["action_checked_at"] != pipeline["review_time"]
        or post_approval_retraction["review_ledger_content_sha256"] == pipeline["review_ledger_content_sha256"]
        or len(post_approval_retraction["review_ledger_content_sha256"]) != 64
        or post_approval_retraction["same_time_original_ledger_cq02_answer"] != ["PROC-07@r2"]
        or post_approval_retraction["current_graph_cq02_answer"] != []
        or post_approval_retraction["unchanged_text_exact_weighted_top1"] != ["K03"]
        or post_approval_retraction["current_graph_guided_top1"] != []
        or post_approval_retraction["proposal_digest_unchanged"] is not True
        or post_approval_retraction["action"] != "insufficient_evidence"
        or post_approval_retraction["tasks_after"] != 0
        or date_claim_retraction["claim_id"] != "CL-007"
        or date_claim_retraction["retracted_at"] != "2026-03-05T09:45:00Z"
        or date_claim_retraction["action_checked_at"] != pipeline["review_time"]
        or date_claim_retraction["review_ledger_content_sha256"] in {
            pipeline["review_ledger_content_sha256"],
            post_approval_retraction["review_ledger_content_sha256"],
        }
        or len(date_claim_retraction["review_ledger_content_sha256"]) != 64
        or date_claim_retraction["current_graph_approved_at_values"] != []
        or date_claim_retraction["current_graph_cq02_answer"] != ["PROC-07@r2"]
        or date_claim_retraction["shacl_conforms"] is not True
        or date_claim_retraction["current_graph_guided_top1"] != ["K03"]
        or date_claim_retraction["proposal_digest_unchanged"] is not True
        or date_claim_retraction["action"] != "insufficient_evidence"
        or date_claim_retraction["tasks_after"] != 0
        or authored_end_date["added_statement"] != "PROC-07@r2 effectiveUntil 2026-03-05"
        or authored_end_date["review_ledger_content_sha256"] != pipeline["review_ledger_content_sha256"]
        or authored_end_date["reviewed_positive_condition_claim_ids"] != ["CL-003", "CL-005", "CL-006"]
        or authored_end_date["baseline_cq02_answer"] != ["PROC-07@r2"]
        or authored_end_date["changed_cq02_answer"] != []
        or authored_end_date["shacl_conforms"] is not True
    ):
        raise ValueError("Reviewed-claim pipeline differs")
    if (
        terms["classes"] != 11
        or terms["object_properties"] != 9
        or terms["datatype_properties"] != 6
        or terms["chinese_labels"] != 26
        or terms["chinese_definitions"] != 26
        or len(terms["checked_term_iris"]) != 26
        or terms["checked_term_iris"] != sorted(set(terms["checked_term_iris"]))
        or any(not iri.startswith(terms["term_namespace"]) for iri in terms["checked_term_iris"])
        or terms["local_reference_check"]["referenced_local_iris"] != 26
        or terms["local_reference_check"]["undeclared_local_iris"] != []
        or terms["local_reference_check"]["range_typo_probe"]["declared_terms_unchanged"] != 26
        or terms["local_reference_check"]["range_typo_probe"]["undeclared_local_iris"] != [
            "https://example.org/ontology-book/Equipmnt"
        ]
        or terms["expert_review_coverage"] != "not_evaluated"
    ):
        raise ValueError("Term documentation coverage differs")
    if impact["only_targetsAsset_range_widened"]["CMP-17_as_Equipment"] is not True:
        raise ValueError("Change impact example differs")
    if (
        revision_contract["cases"]["approved_missing_type_only"]["current_shacl_conforms"] is not True
        or revision_contract["cases"]["approved_missing_type_only"]["cq02_answer"] != ["PROC-07@r2"]
        or revision_contract["cases"]["approved_missing_type_only"]["mapping_contract_issues"] != [
            {"revision": "PROC-07@r2", "code": "approved_type_missing"}
        ]
    ):
        raise ValueError("Revision status/type mapping counterexample differs")
    if (
        class_migration["cases"]["remove_definition_only"]["old_shape_focus_candidates"] != 2
        or class_migration["cases"]["remove_definition_and_types_keep_old_shape"]["old_shape_focus_candidates"] != 0
        or class_migration["cases"]["remove_definition_and_types_keep_old_shape"]["CQ-02_answer"] != ["PROC-07@r2"]
        or class_migration["cases"]["same_with_missing_r2_date"]["shacl_conforms"] is not True
        or class_migration["cases"]["replacement_shape_catches_missing_date"]["shacl_conforms"] is not False
        or class_migration["cases"]["replacement_shape_catches_missing_date"]["shacl_violation_focus"] != ["PROC-07@r2"]
    ):
        raise ValueError("Class removal / validation-target migration differs")
    return {
        "synthetic_data_only": False,
        "book": book,
        "two_scans": json.loads(run("examples/practice/claims.py")),
        "practice_v213": json.loads(run("examples/practice/replay.py")),
        "learning_lab": {key: json.loads(run("lab.py", "case", key)) for key in
                         ("trace", "compare", "invoice", "pump", "scope", "batch", "retrieval",
                          "delay", "timeout", "tool", "pilot", "delivery", "correction", "alias", "device", "ontime")},
        "bids": {
            "chapters_replayed": replayed,
            "originals": len(json.loads((HERE / "bids/inventory.json").read_text(encoding="utf-8"))),
            "scores_by_version": [6, 4, 6],
            "w1_before_and_after_amendment": [8, 3],
            "w2_after_correction": 8,
            "matched_sql_pairs": 9,
            "mode": "fixed synthetic inputs with isolated local operations",
        },
        "first_steps": first_steps,
        "runtime_scope": runtime_scope,
        "feedback_practice": practice,
        "tbox_abox_inputs": inference_inputs,
        "runtime_replay": runtime_replay,
        "application_lists": application_lists,
        "architecture_export": architecture_export,
        "platform_receipts": platform_receipts,
        "pilot_measures": pilot_measures,
        "platform_mapping": platform_mapping,
        "appendix_course_rooms": course_room_answers(),
        "catalog_migration_rows": [
            list(ast.literal_eval(line))
            for line in run("examples/05-engineering/ch24-migration/check24.py").splitlines()
        ],
        "public_tender_review": public_tender_rows(),
        "cq_explanations": {
            "source_sha256": cq_explanations["source_sha256"],
            "questions": list(questions),
            "rows_checked": {key: len(value["rows"]) for key, value in questions.items()},
            "answers": {key: value["answer"] for key, value in questions.items()},
        },
        "cq02_explanation": {
            "source_sha256": cq02_explanation["source_sha256"],
            "answer": cq02_explanation["answer"],
            "excluded": {
                row["revision_id"]: row["exclusion_reasons"]
                for row in cq02_explanation["rows"]
                if not row["selected"]
            },
        },
        "ch01_revision_dates": revision_dates,
        "ch02_core": {
            "notes": core["library"],
            "target_violations": {name: row["violations"] for name, row in core["orders"].items()},
            "members": core["sharing"],
            "first_saving": {name: row["first_saving"] for name, row in core["hours"].items()},
        },
        "ch03_scope": {
            "contract_lists": {key: scope["list"]["S1"][key] for key in ("候选", "待核", "排除")},
            "coverage": scope["zero"],
            "changes": scope["change"],
        },
        "ch04_lifecycle": {
            "rounds": {key: answer["可借"] for key, answer in lifecycle["rounds"].items()},
            "reservation_active": lifecycle["noon"]["预约有效"],
            "resources": ch04_catalog["catalog"],
            "desk": lifecycle["release"]["11:05 服务台"],
            "proxy": lifecycle["identity"]["请人代办"],
            "recovery": {key: answer["可借"] for key, answer in lifecycle["restore"].items()},
        },
        "ch05_terms": {
            "accepted": ch05_terms["lots"]["确认合格"],
            "unverified": ch05_terms["lots"]["合格与否待核"],
            "after_signer_change": ch05_terms["review"]["B02 的签署人改为周工"]["确认合格"],
            "historical_bounds": [s["合格批数范围"] for s in ch05_terms["history"].values()],
            "temperature": ch05_terms["temperature"]["原表"],
            "issued_by_cutoff": ch05_terms["dates"]["按正式发布日期列入"],
            "labels": vocabulary["labels"],
            "expanded_documents": [s["W 及下位"] for s in vocabulary["topics"].values()],
        },
        "modeling_06_10": modeling_chapters,
        "cq02_input_sensitivity": {
            "actual_answers": cq02_sensitivity["actual_answers"],
            "fixed_r2_answer_passes": cq02_sensitivity["fixed_r2_answer_passes"],
            "fixed_empty_answer_passes": cq02_sensitivity["fixed_empty_answer_passes"],
        },
        "cq04_record_scope": {
            item["case"]: {
                "recorded": item["answers"]["cq04_recorded_target"]["json"],
                "approved_effective": item["answers"]["cq02_approved_effective_EQ-18"]["json"],
            }
            for item in cq04_scope["cases"]
        },
        "cq05_event_type_contrast": {
            "original_answers": cq05_type["original_answers"],
            "type_changed_answers": cq05_type["type_changed_in_memory"]["answers"],
        },
        "effective_time_boundary_days": temporal_baseline,
        "two_time_counterfactual": {
            "recorded_versions": two_time["recorded_versions"],
            "changed_business_field": two_time["changed_business_field"],
            "approval_status_unchanged": two_time["approval_status_unchanged"],
            "approval_withdrawal_simulated": two_time["approval_withdrawal_simulated"],
            "answers": two_time["answers"],
        },
        "rule_version_counterfactual": {
            "cases": rule_version["cases"],
            "selection_policy_approved": rule_version["selection_policy_approved"],
            "action_executed": rule_version["action_executed"],
        },
        "review_publication_timeline": {
            "candidate_ingestion_time_recorded": review_time["candidate_ingestion_time_recorded"],
            "database_system_time_recorded": review_time["database_system_time_recorded"],
            "source_reported_effective_from": review_time["source_reported_effective_from"],
            "source_reported_approved_on": review_time["source_reported_approved_on"],
            "observations": review_time["observations"],
        },
        "ontology_checks": list(required),
        "current_reviewed_claims": reviewed_ids,
        "sqlite_snapshot_rows": sqlite_mapping["source_rows"],
        "sqlite_mapped_claims": len(sqlite_mapping["mapped_claims"]),
        "sqlite_current_published_target": sqlite_mapping["current_published_target"],
        "provenance_projection": provenance,
        "source_locator_bounds": locator_bounds,
        "review_suffix_integrity": review_suffix,
        "source_polarity_counterexample": source_polarity,
        "identity_counterexample": {
            "same_name_candidates": identity["same_name_candidates"],
            "without_link_targets": identity["without_link"]["WO-04_targets_after_owlrl"],
            "reviewed_link_targets": identity["reviewed_link"]["WO-04_targets_after_owlrl"],
            "false_link_targets": identity["false_link_counterfactual"]["WO-04_targets_after_owlrl"],
            "false_link_other_project_assets": identity["false_link_counterfactual"]["PRJ-99_assets_after_owlrl"],
            "source_record_id": identity["source_record_vs_equipment"]["source_record_id"],
            "distinct_record_targets": identity["source_record_vs_equipment"]["without_sameAs"]["WO-04_targets_after_owlrl"],
            "conflated_record_targets": identity["source_record_vs_equipment"]["false_sameAs_counterfactual"]["WO-04_targets_after_owlrl"],
            "conflated_equipment_is_source_record": identity["source_record_vs_equipment"]["false_sameAs_counterfactual"]["EQ-17_is_source_record_after_owlrl"],
        },
        "measurement_context": {
            "normalized_pascal": measurement_values["READ-MPA"]["pascals"],
            "same_context_candidate": measurement_pairs["READ-KPA"]["same_reading_candidate"],
            "specification_candidate": measurement_pairs["DESIGN-MPA"]["same_reading_candidate"],
            "later_time_candidate": measurement_pairs["READ-LATER"]["same_reading_candidate"],
            "unitless_status": measurement_values["READ-NO-UNIT"]["status"],
            "same_record_identity_proven": measurement["same_record_identity_proven"],
        },
        "reviewed_relational_view": {
            "raw_targets": [row["asset_id"] for row in reviewed_relation["raw_source_rows"]],
            "unfiltered_view_targets": reviewed_relation["unfiltered_view_targets"],
            "early_targets": [row["asset_id"] for row in reviewed_relation["snapshots"]["early"]["rows"]],
            "gap_targets": [row["asset_id"] for row in reviewed_relation["snapshots"]["gap_after_retraction"]["rows"]],
            "current_targets": [row["asset_id"] for row in reviewed_relation["snapshots"]["current"]["rows"]],
            "published_current_targets": reviewed_relation["published_current_targets"],
            "ontop_tested": reviewed_relation["ontop_tested"],
        },
        "dataset_scope": {
            "default_targets": dataset_scope["default_targets"],
            "current_targets": dataset_scope["current_targets"],
            "all_graph_matches": dataset_scope["all_graph_matches"],
            "validation_scopes": dataset_scope["validation_scopes"],
            "shacl_server_tested": dataset_scope["shacl_server_tested"],
            "permissions_tested": dataset_scope["permissions_tested"],
        },
        "validation_gate": {
            "post_write_violation_remains": validation_gate["write_then_check"]["bad_record_remains"],
            "pre_publish_bad_rejected": not validation_gate["check_then_publish_bad"]["bad_record_published"],
            "pre_publish_good_accepted": validation_gate["check_then_publish_repaired"]["good_record_published"],
            "interleaved_blind_merge_targets": validation_gate["interleaved_writes"]["blind_merge_targets"],
            "interleaved_blind_merge_conforms": validation_gate["interleaved_writes"]["blind_merge_validation"]["conforms"],
            "persistent_transaction_tested": validation_gate["persistent_transaction_tested"],
        },
        "revision_overlap_counterfactual": {
            "candidates": revision_conflict["overlap_counterfactual"]["candidates"],
            "shacl_conforms": revision_conflict["overlap_counterfactual"]["shacl_conforms"],
            "interval_overlap_pairs": revision_conflict["overlap_counterfactual"]["interval_overlap_pairs"],
            "scope_controls": revision_conflict["scope_controls"],
            "answer_status": revision_conflict["overlap_counterfactual"]["answer_policy"]["status"],
        },
        "cq02_endpoint_multivalue_counterfactual": {
            "raw_answers": [row["raw_cq02_answers"] for row in endpoint_values["cases"]],
            "published_shapes_conform": [row["published_shapes"]["conforms"] for row in endpoint_values["cases"]],
            "temporary_max_count_conform": [row["temporary_max_count_shape"]["conforms"] for row in endpoint_values["cases"]],
            "candidate_policy_approved": endpoint_values["candidate_policy_approved"],
        },
        "retrieval_positive_questions": retrieval["summary"]["positive_questions"],
        "generation_prompt_plan": {
            "paired_jobs": generation_plan["job_count"],
            "model_called": False,
        },
        "empty_query_reference_counterexample": {
            "query_rows": query_ref["query_rows"],
            "mechanical_pointer_valid": [
                case["mechanical_check"]["pointer_valid"] for case in query_ref["cases"]
            ],
            "semantic_support_checked": False,
            "model_called": False,
        },
        "retrieval_text_hits": retrieval["summary"]["text_evidence_hits"],
        "retrieval_text_exact_weighted_hits": retrieval["summary"]["text_exact_weighted_evidence_hits"],
        "retrieval_structured_hits": retrieval["summary"]["structured_evidence_hits"],
        "retrieval_graph_projection_counterfactual": {
            "edge_rows": len(graph_projection["teaching_edge_projection"]),
            "baseline_cq02_answer": graph_projection["baseline"]["cq02_answer"],
            "postponed_start_same_edges": graph_projection["postpone_r2_start"]["same_edge_projection"],
            "postponed_start_cq02_answer": graph_projection["postpone_r2_start"]["cq02_answer"],
            "draft_same_edges": graph_projection["make_r2_draft"]["same_edge_projection"],
            "draft_cq02_answer": graph_projection["make_r2_draft"]["cq02_answer"],
            "graphrag_run": False,
        },
        "retrieval_link_counterfactual": {
            "baseline_structured_top1": link_errors["baseline"]["structured_top1"],
            "missing_link_top1": link_errors["missing_link"]["structured_top1"],
            "false_link_top1": link_errors["false_link"]["structured_top1"],
        },
        "retrieval_visibility_counterfactual": {
            "A_filter_after_top1": access_scope["A"]["filter_after_top1"],
            "A_filter_before_top1": access_scope["A"]["filter_before_top1"],
            "B_unscoped_graph_answer": access_scope["B"]["unsafe_unscoped_graph_answer_for_internal_comparison"],
            "B_authorized_graph_answer": access_scope["B"]["authorized_graph_answer"],
            "stale_acl_source_can_read_K03": access_scope["revocation_without_acl_sync"]["source_can_read_revoked_chunk"],
            "stale_acl_index_top1": access_scope["revocation_without_acl_sync"]["stale_index_top1_for_internal_comparison"],
            "stale_acl_current_scope_top1": access_scope["revocation_without_acl_sync"]["current_source_scope_top1"],
            "real_permissions_tested": False,
        },
        "retrieval_index_freshness_counterfactual": {
            "k03_required_claim_ids": index_freshness["k03_required_claim_ids"],
            "baseline_graph_answer": index_freshness["baseline"]["graph_answer"],
            "after_retraction_graph_answer": index_freshness["after_review_retraction"]["graph_answer"],
            "unchanged_text_top1": index_freshness["after_review_retraction"]["unchanged_index_exact_weighted_text_top1"],
            "missing_k03_dependencies": index_freshness["after_review_retraction"]["missing_k03_dependencies"],
            "approval_date_only_graph_answer": index_freshness["approval_date_only_retraction"]["graph_answer"],
            "approval_date_only_structured_top1": index_freshness["approval_date_only_retraction"]["structured_top1"],
            "approval_date_only_k03_eligible": index_freshness["approval_date_only_retraction"]["k03_eligible_for_current_answer"],
            "real_index_sync_tested": False,
        },
        "citation_pointer_scenarios": len(citations["cases"]),
        "action_scenarios": len(actions["audit"]),
        "lost_acknowledgement_counterfactual": {
            "caller_observation": "no_response",
            "possible_first_attempt_task_counts": [
                row["test_harness_task_count"]
                for row in unknown_outcome["indistinguishable_to_caller"]
            ],
            "blind_retry_task_count": len(
                unknown_outcome["blind_retry_without_service_contract"]["test_harness_task_ids"]
            ),
            "stable_key_recovered_task_id": unknown_outcome["service_contract_with_stable_key"]
            ["retry_result"]["task_id"],
            "external_service_contacted": False,
        },
        "overlapping_revision_action_outcome": overlap_action["outcome"],
        "retracted_source_before_action_outcome": retracted_before_action["outcome"],
        "retry_after_source_retraction_outcome": retry_after_retraction["outcome"],
        "retry_after_source_retraction_task_id": retry_after_retraction["task_id"],
        "simulated_review_tasks": len(actions["final_state"]["review_tasks"]),
        "reviewed_claim_pipeline": {
            "applicability_claim": pipeline["cq02_applicability_source"]["claim_id"],
            "cq02_revision": pipeline["cq02_answer"][0],
            "teaching_chunk": pipeline["selected_teaching_chunk"],
            "simulated_task": pipeline["simulated_action"]["task"]["id"],
            "claim_exclusion_blocks_answer": True,
            "same_empty_answer_shacl_contrast": {
                "without_CL-003_conforms": pipeline["without_applicability_claim"]["shacl_conforms"],
                "without_CL-006_conforms": pipeline["without_effective_start_claim"]["shacl_conforms"],
            },
            "same_review_time_ledger_comparison": {
                "review_as_of": pipeline["review_time"],
                "original_ledger_content_sha256": pipeline["review_ledger_content_sha256"],
                "original_cq02_answer": post_approval_retraction["same_time_original_ledger_cq02_answer"],
                "retracted_ledger_content_sha256": post_approval_retraction["review_ledger_content_sha256"],
                "retracted_cq02_answer": post_approval_retraction["current_graph_cq02_answer"],
                "document_date_retracted_ledger_content_sha256": date_claim_retraction["review_ledger_content_sha256"],
                "document_date_retracted_cq02_answer": date_claim_retraction["current_graph_cq02_answer"],
            },
            "post_approval_retraction": {
                "current_graph_answer": post_approval_retraction["current_graph_cq02_answer"],
                "unchanged_text_top1": post_approval_retraction["unchanged_text_exact_weighted_top1"],
                "action": post_approval_retraction["action"],
                "tasks_after": post_approval_retraction["tasks_after"],
            },
            "document_date_claim_retraction": {
                "current_graph_answer": date_claim_retraction["current_graph_cq02_answer"],
                "graph_guided_top1": date_claim_retraction["current_graph_guided_top1"],
                "action": date_claim_retraction["action"],
                "tasks_after": date_claim_retraction["tasks_after"],
            },
            "authored_end_date_counterfactual": {
                "reviewed_positive_condition_claim_ids": authored_end_date["reviewed_positive_condition_claim_ids"],
                "baseline_answer": authored_end_date["baseline_cq02_answer"],
                "changed_answer": authored_end_date["changed_cq02_answer"],
                "shacl_conforms": authored_end_date["shacl_conforms"],
            },
        },
        "machine_readable_chinese_definitions": terms["chinese_definitions"],
        "term_documentation_measurement": {
            "term_namespace": terms["term_namespace"],
            "terms_checked": len(terms["checked_term_iris"]),
            "ontology_sha256": terms["ontology_sha256"],
            "checker_sha256": terms["checker_sha256"],
            "undeclared_local_iris": terms["local_reference_check"]["undeclared_local_iris"],
            "range_typo_probe_undeclared_iris": terms["local_reference_check"]["range_typo_probe"]["undeclared_local_iris"],
            "expert_review_coverage": terms["expert_review_coverage"],
        },
        "revision_mapping_contract": {
            "cases": len(revision_contract["cases"]),
            "approved_type_gap_escapes_current_shacl": revision_contract["cases"]["approved_missing_type_only"]["current_shacl_conforms"],
            "approved_type_gap_keeps_cq02_answer": revision_contract["cases"]["approved_missing_type_only"]["cq02_answer"],
            "extra_mapping_check_flags_gap": bool(revision_contract["cases"]["approved_missing_type_only"]["mapping_contract_issues"]),
        },
        "approved_revision_class_migration": {
            "cases": len(class_migration["cases"]),
            "definition_removal_leaves_old_shape_targets": class_migration["cases"]["remove_definition_only"]["old_shape_focus_candidates"],
            "type_removal_leaves_cq02_answer": class_migration["cases"]["remove_definition_and_types_keep_old_shape"]["CQ-02_answer"],
            "old_shape_misses_missing_date": class_migration["cases"]["same_with_missing_r2_date"]["shacl_conforms"],
            "replacement_shape_flags_missing_date": not class_migration["cases"]["replacement_shape_catches_missing_date"]["shacl_conforms"],
        },
        "unverified": [
            "external database synchronization",
            "Ontop and R2RML virtual RDF query over an audited SQL view",
            "real enterprise sources",
            "semantic review of Chinese negation and exceptions",
            "authentic enterprise provenance and independent review of synthetic status, dates, and event",
            "external ontology imports",
            "external client compatibility after ontology term retirement",
            "full PROV consistency and constraints validation",
            "LLM answer generation",
            "automated claim-citation semantic support and attribution faithfulness",
            "authenticated approvals",
            "durable unattended approval queue and resume",
            "external task service idempotency and lost-acknowledgement recovery",
            "server-side validation-before-commit gate",
            "production permissions and concurrency",
            "production index freshness and cache invalidation",
            "domain expert review",
            "independent reader trials and blinded scoring",
            "observed enterprise costs or realized savings",
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare with saved integrated report")
    parser.add_argument("--write", action="store_true", help="atomically update the saved report after review")
    args = parser.parse_args()
    if args.check and args.write:
        parser.error("--check and --write are mutually exclusive")
    result = report()
    if args.check:
        saved = json.loads((HERE / "results.json").read_text(encoding="utf-8"))
        if saved != result:
            raise SystemExit("Full case report differs from the saved result")
    output = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.write:
        temporary = HERE / "results.json.tmp"
        temporary.write_text(output, encoding="utf-8")
        temporary.replace(HERE / "results.json")
    print(output, end="")


if __name__ == "__main__":
    main()
