"""Run every fixed synthetic example and check the book's local navigation."""

from __future__ import annotations

import argparse
import ast
import json
import re
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent


def run(script: str, *args: str) -> str:
    return subprocess.check_output(
        [sys.executable, str(ROOT / script), *args],
        cwd=ROOT,
        text=True,
    )


def check_book_files() -> dict:
    chapters = {}
    for number in range(1, 16):
        matches = list((ROOT / "book").glob(f"{number:02d}-*.md"))
        if len(matches) != 1:
            raise ValueError(f"Chapter {number} must have exactly one Markdown file")
        chapters[number] = matches[0]
    actual_headings = {}
    for chapter_number, path in chapters.items():
        for line in path.read_text(encoding="utf-8").splitlines():
            match = re.match(r"^#{2,3}\s+(\d+(?:\.\d+){1,2})[\s　]+(.+)$", line)
            if not match:
                continue
            heading_number, title = match.groups()
            if int(heading_number.split(".")[0]) != chapter_number or heading_number in actual_headings:
                raise ValueError(f"Duplicate or misplaced chapter heading: {heading_number}")
            actual_headings[heading_number] = title.strip()
    outline_headings = {}
    for line in (ROOT / "book" / "目录.md").read_text(encoding="utf-8").splitlines():
        match = re.match(r"^\s*-\s+(\d+(?:\.\d+){1,2})\s+(.+)$", line)
        if match:
            number, title = match.groups()
            if number in outline_headings:
                raise ValueError(f"Duplicate outline heading: {number}")
            outline_headings[number] = title.strip()
    if outline_headings != actual_headings:
        mismatched = [
            number
            for number in sorted(set(outline_headings) | set(actual_headings))
            if outline_headings.get(number) != actual_headings.get(number)
        ]
        raise ValueError(f"Outline differs from chapter headings: {mismatched[:10]}")
    bad_links = []
    markdown_files = [path for path in ROOT.rglob("*.md") if ".venv" not in path.parts]
    for path in markdown_files:
        content = path.read_text(encoding="utf-8")
        for raw in re.findall(r"(?<!!)\[[^\]]+\]\(([^)]+)\)", content):
            local = raw.split("#", 1)[0]
            if local and not local.startswith(("http:", "https:", "mailto:")):
                if not (path.parent / local).exists():
                    bad_links.append(f"{path.relative_to(ROOT)} -> {raw}")
    if bad_links:
        raise ValueError("Broken local Markdown links: " + "; ".join(bad_links))
    for script in ROOT.glob("examples/**/*.py"):
        ast.parse(script.read_text(encoding="utf-8"))
    for fixture in ROOT.glob("examples/**/*.json"):
        json.loads(fixture.read_text(encoding="utf-8"))
    return {
        "chapters": len(chapters),
        "outline_headings_checked": len(actual_headings),
        "markdown_files_checked": len(markdown_files),
        "broken_local_links": 0,
    }


def report() -> dict:
    book = check_book_files()
    temporal_baseline = json.loads(run("examples/case/temporal_baseline.py"))
    if temporal_baseline != {
        "2026-02-28": ["PROC-07@r1"],
        "2026-03-01": ["PROC-07@r2"],
        "2026-03-05": ["PROC-07@r2"],
    }:
        raise ValueError("The effective-time boundary-day exercise differs")
    two_time = json.loads(run("examples/case/bitemporal_revisions.py", "--check"))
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
        or [
            (item["business_on"], item["known_on"], item["applicable_revisions"])
            for item in two_time["answers"]
        ] != expected_two_time
    ):
        raise ValueError("The two-time correction exercise differs")
    review_time = json.loads(run("examples/full_case/check_review_timeline.py", "--check"))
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
    ontology = run("examples/ontology/verify_all.py")
    required = (
        "JSON baseline: 5/5",
        "Five local modules match ontology.ttl: 109 triples",
        "RDF mapping matches JSON: 64 triples",
        "SPARQL queries: 5/5",
        "OWL-RL entailments: 2/2",
        "Negative assertion contrast: missing, rejected, explicit, and same-pair cases differ",
        "CQ/model contrast: instance answers stay 5/5; Asset entailment disappears",
        "Qualified applicability: direct dates mispair; relation records select correctly",
        "Class mapping strength: subclass is one-way; equivalence also types review as maintenance",
        "SKOS topic path finds both resources; OWL subclass types only the revision",
        "Local OWL import closure: 3 documents; missing import rejected",
        "Local OWL import lock: 3 documents; same-version content drift rejected",
        "SHACL scenarios: 4/4",
        "Functional-property contrast: OWL entails sameAs; raw SHACL flags two values",
        "SHACL subclass paths: data-graph edges apply without pre-inference",
        "SHACL inference-mode contrast: no inference rejects; RDFS inference passes",
        "Disjointness contrast: only wrong target plus temporary axiom reports a conflict",
    )
    ontology_lines = set(ontology.splitlines())
    if any(line not in ontology_lines for line in required):
        raise ValueError("Ontology integration output differs from the expected teaching case")
    ingest = run("examples/ingest/verify_ingest.py", "--check")
    reviewed_ids = ["CL-002", "CL-003", "CL-005", "CL-006", "CL-007", "CL-008", "CL-009", "CL-010", "CL-011"]
    current_line = next((line for line in ingest.splitlines() if line.startswith("current: ")), None)
    if current_line != "current: " + ", ".join(reviewed_ids):
        raise ValueError("Current reviewed claims differ")
    sqlite_mapping = json.loads(run("examples/ingest/sqlite_mapping.py"))
    if (
        sqlite_mapping["source_rows"] != 2
        or len(sqlite_mapping["mapped_claims"]) != 2
        or sqlite_mapping["current_published_target"] != "EQ-17"
    ):
        raise ValueError("SQLite snapshot mapping differs")
    provenance = json.loads(run("examples/ingest/prov_projection.py", "--check"))
    if (
        provenance["candidate_statements"] != 11
        or provenance["historically_published"] != 10
        or provenance["currently_published"] != 9
        or provenance["retracted_publications"] != 1
    ):
        raise ValueError("Provenance projection differs from the review ledger")
    identity = json.loads(run("examples/ingest/identity_reconciliation.py", "--check"))
    if (
        identity["same_name_candidates"] != ["PUMP-A-17", "PUMP-A-99"]
        or identity["without_link"]["WO-04_targets_after_owlrl"] != ["EQ-17"]
        or identity["reviewed_link"]["WO-04_targets_after_owlrl"] != ["EQ-17", "PUMP-A-17"]
        or identity["false_link_counterfactual"]["WO-04_targets_after_owlrl"] != ["EQ-17", "PUMP-A-99"]
        or identity["false_link_counterfactual"]["PRJ-99_assets_after_owlrl"] != ["EQ-17", "PUMP-A-99"]
    ):
        raise ValueError("Cross-system identity counterexample differs")
    measurement = json.loads(run("examples/case/measurement_semantics.py", "--check"))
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
    dataset_scope = json.loads(run("examples/architecture/dataset_scope.py", "--check"))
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
    validation_gate = json.loads(run("examples/architecture/validation_gate.py", "--check"))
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
        or any(validation_gate[key] for key in (
            "persistent_transaction_tested",
            "concurrent_writes_tested",
            "server_endpoint_tested",
        ))
    ):
        raise ValueError("The in-memory validation and publication order differs")
    revision_conflict = json.loads(run("examples/ontology/check_revision_conflict.py", "--check"))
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
    retrieval = json.loads(run("examples/retrieval/evaluate.py", "--check"))
    generation_plan = json.loads(run("examples/retrieval/generation_trial.py", "--check"))
    link_errors = json.loads(run("examples/retrieval/check_link_errors.py", "--check"))
    access_scope = json.loads(run("examples/retrieval/check_access_scope.py", "--check"))
    index_freshness = json.loads(run("examples/retrieval/check_index_freshness.py", "--check"))
    citations = json.loads(run("examples/retrieval/check_citations.py", "--check"))
    actions = json.loads(run("examples/actions/simulate.py", "--check"))
    terms = json.loads(run("examples/governance/check_quality.py", "--check"))
    impact = json.loads(run("examples/governance/change_impact.py", "--check"))
    revision_contract = json.loads(run("examples/governance/check_revision_contract.py", "--check"))
    class_migration = json.loads(run("examples/governance/class_migration.py", "--check"))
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
        generation_plan["status"] != "prompt_plan_checked_no_model_called"
        or generation_plan["question_count"] != 5
        or generation_plan["job_count"] != 10
        or generation_plan["cq02_text_refs"] != ["K09"]
        or generation_plan["cq02_structured_refs"] != ["Q", "K03"]
        or generation_plan["cq04_structured_rows"] != []
    ):
        raise ValueError("Optional model generation prompt plan differs")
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
        or index_freshness["after_review_retraction"]["graph_answer"] != []
        or index_freshness["after_review_retraction"]["unchanged_index_exact_weighted_text_top1"] != ["K03"]
        or index_freshness["after_review_retraction"]["missing_k03_dependencies"] != ["CL-003"]
        or index_freshness["after_review_retraction"]["k03_eligible_for_current_answer"] != []
        or index_freshness["baseline"]["k03_text_sha256"] != index_freshness["after_review_retraction"]["k03_text_sha256"]
    ):
        raise ValueError("Retracted-review / stale-text counterfactual differs")
    if citations["counts"] != {
        "valid_pointer_only": 3,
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
    if (
        len(actions["audit"]) != 12
        or len(actions["final_state"]["review_tasks"]) != 1
        or overlap_action is None
        or approved_action is None
        or retracted_before_action is None
        or retry_after_retraction is None
        or overlap_action["outcome"] != "ambiguous_revision"
        or overlap_action["tasks_after"] != 0
        or overlap_action["proposal_digest"] != approved_action["proposal_digest"]
        or retracted_before_action["outcome"] != "insufficient_evidence"
        or retracted_before_action["tasks_after"] != 0
        or retracted_before_action["proposal_digest"] != approved_action["proposal_digest"]
        or retry_after_retraction["outcome"] != "idempotent_replay"
        or retry_after_retraction["tasks_after"] != 1
        or retry_after_retraction["proposal_digest"] != approved_action["proposal_digest"]
        or actions["source_retraction_counterfactual"]["current_revision_in_unchanged_case_records"] != ["PROC-07@r2"]
    ):
        raise ValueError("Action simulation differs")
    pipeline = json.loads(run("examples/full_case/run_pipeline.py", "--check"))
    if (
        pipeline["reviewed_claim_ids"] != reviewed_ids
        or not pipeline["reviewed_view_shacl_conforms"]
        or pipeline["cq02_answer"] != ["PROC-07@r2"]
        or pipeline["selected_teaching_chunk"] != "K03"
        or pipeline["simulated_action"]["outcome"] != "applied"
        or pipeline["without_applicability_claim"]["cq02_answer"] != []
        or pipeline["without_work_order_target_claim"]["cq03_answer"] != []
        or pipeline["without_revision_status_claim"]["cq02_answer"] != []
        or pipeline["without_event_type_claim"]["cq05_answer"] != []
        or pipeline["without_event_evidence_in_proposal"] != {"action": "insufficient_evidence", "tasks_after": 0}
    ):
        raise ValueError("Reviewed-claim pipeline differs")
    if terms["chinese_definitions"] != 26:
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
        "synthetic": True,
        "book": book,
        "effective_time_boundary_days": temporal_baseline,
        "two_time_counterfactual": {
            "recorded_versions": two_time["recorded_versions"],
            "answers": two_time["answers"],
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
        "identity_counterexample": {
            "same_name_candidates": identity["same_name_candidates"],
            "without_link_targets": identity["without_link"]["WO-04_targets_after_owlrl"],
            "reviewed_link_targets": identity["reviewed_link"]["WO-04_targets_after_owlrl"],
            "false_link_targets": identity["false_link_counterfactual"]["WO-04_targets_after_owlrl"],
            "false_link_other_project_assets": identity["false_link_counterfactual"]["PRJ-99_assets_after_owlrl"],
        },
        "measurement_context": {
            "normalized_pascal": measurement_values["READ-MPA"]["pascals"],
            "same_context_candidate": measurement_pairs["READ-KPA"]["same_reading_candidate"],
            "specification_candidate": measurement_pairs["DESIGN-MPA"]["same_reading_candidate"],
            "later_time_candidate": measurement_pairs["READ-LATER"]["same_reading_candidate"],
            "unitless_status": measurement_values["READ-NO-UNIT"]["status"],
            "same_record_identity_proven": measurement["same_record_identity_proven"],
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
            "persistent_transaction_tested": validation_gate["persistent_transaction_tested"],
        },
        "revision_overlap_counterfactual": {
            "candidates": revision_conflict["overlap_counterfactual"]["candidates"],
            "shacl_conforms": revision_conflict["overlap_counterfactual"]["shacl_conforms"],
            "interval_overlap_pairs": revision_conflict["overlap_counterfactual"]["interval_overlap_pairs"],
            "scope_controls": revision_conflict["scope_controls"],
            "answer_status": revision_conflict["overlap_counterfactual"]["answer_policy"]["status"],
        },
        "retrieval_positive_questions": retrieval["summary"]["positive_questions"],
        "generation_prompt_plan": {
            "paired_jobs": generation_plan["job_count"],
            "model_called": False,
        },
        "retrieval_text_hits": retrieval["summary"]["text_evidence_hits"],
        "retrieval_text_exact_weighted_hits": retrieval["summary"]["text_exact_weighted_evidence_hits"],
        "retrieval_structured_hits": retrieval["summary"]["structured_evidence_hits"],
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
            "baseline_graph_answer": index_freshness["baseline"]["graph_answer"],
            "after_retraction_graph_answer": index_freshness["after_review_retraction"]["graph_answer"],
            "unchanged_text_top1": index_freshness["after_review_retraction"]["unchanged_index_exact_weighted_text_top1"],
            "missing_k03_dependencies": index_freshness["after_review_retraction"]["missing_k03_dependencies"],
            "real_index_sync_tested": False,
        },
        "citation_pointer_scenarios": len(citations["cases"]),
        "action_scenarios": len(actions["audit"]),
        "overlapping_revision_action_outcome": overlap_action["outcome"],
        "retracted_source_before_action_outcome": retracted_before_action["outcome"],
        "retry_after_source_retraction_outcome": retry_after_retraction["outcome"],
        "simulated_review_tasks": len(actions["final_state"]["review_tasks"]),
        "reviewed_claim_pipeline": {
            "applicability_claim": pipeline["cq02_applicability_source"]["claim_id"],
            "cq02_revision": pipeline["cq02_answer"][0],
            "teaching_chunk": pipeline["selected_teaching_chunk"],
            "simulated_task": pipeline["simulated_action"]["task"]["id"],
            "claim_exclusion_blocks_answer": True,
        },
        "machine_readable_chinese_definitions": terms["chinese_definitions"],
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
            "real enterprise sources",
            "authentic enterprise provenance and independent review of synthetic status, dates, and event",
            "external ontology imports",
            "external client compatibility after ontology term retirement",
            "full PROV consistency and constraints validation",
            "LLM answer generation",
            "automated claim-citation semantic support and attribution faithfulness",
            "authenticated approvals",
            "server-side validation-before-commit gate",
            "production permissions and concurrency",
            "production index freshness and cache invalidation",
            "domain expert review",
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
