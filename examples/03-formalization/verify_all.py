"""Run the book's first end-to-end ontology example checks."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[2]
CASE = ROOT / "examples" / "shared" / "case"
CH11 = HERE / "ch11-rdf"
CH12 = HERE / "ch12-owl"
CH13 = HERE / "ch13-sparql"
CH14 = HERE / "ch14-validation"
CH15 = HERE / "ch15-quality"


def run(script: Path, *args: str) -> str:
    return subprocess.check_output([sys.executable, str(script), *args], text=True)


def main() -> None:
    expected = json.loads((CASE / "expected-answers.json").read_text(encoding="utf-8"))
    baseline = json.loads(run(CASE / "answer_baseline.py"))
    if baseline != expected:
        raise SystemExit("Plain JSON baseline differs from expected answers")
    print("JSON baseline: 5/5")

    print(run(CH12 / "assemble_modules.py", "--check").strip())
    print(run(CH11 / "build_graph.py", "--check").strip())
    query_output = run(CH13 / "run_queries.py", "--check")
    run(CH13 / "check_receipts.py", "--check")
    run(CH13 / "check_notices.py", "--check")
    run(CH15 / "check_thresholds.py", "--check")
    if "All five SPARQL answers match" not in query_output:
        raise SystemExit("SPARQL query check did not confirm the fixture")
    print("SPARQL queries: 5/5")
    projection = json.loads(run(CH11 / "check_record_id_projection.py", "--check"))
    if (
        projection["published_cq01_ids"] != ["EQ-17", "EQ-18"]
        or projection["cq01_ids_after_addition"] != ["EQ-17", "EQ-17", "EQ-18"]
        or projection["distinct_ids_after_addition"] != ["EQ-17", "EQ-18"]
        or len({row["node_iri"] for row in projection["identity_preserving_rows"][:2]}) != 2
        or projection["entailment_used"] is not False
    ):
        raise SystemExit("Local-ID projection / node-identity contrast differs")
    print("CQ-01 identity projection: same local ID hides two node IRIs; DISTINCT hides the repeated row")
    parameters = json.loads(run(CH13 / "check_cq02_parameters.py", "--check"))
    if (
        [item["bound_query_answer"] for item in parameters["cases"]]
        != [["PROC-07@r2"], [], ["PROC-07@r1"]]
        or [item["fixed_query_matches_expected"] for item in parameters["cases"]]
        != [True, False, False]
        or parameters["entailment_used"] is not False
    ):
        raise SystemExit("CQ-02 parameter binding contrast differs")
    print("CQ-02 parameters: fixed query ignores new inputs; bound query follows asset and date")

    endpoints = json.loads(run(CH13 / "check_cq02_endpoint_multivalue.py", "--check"))
    endpoint_cases = endpoints["cases"]
    if (
        endpoints["source_r2_effective_until"] is not None
        or endpoints["candidate_policy_approved"] is not False
        or [item["raw_cq02_answers"] for item in endpoint_cases] != [
            ["PROC-07@r2"], ["PROC-07@r2"], ["PROC-07@r2", "PROC-07@r2"]
        ]
        or [item["published_shapes"]["conforms"] for item in endpoint_cases]
        != [True, True, True]
        or [item["temporary_max_count_shape"]["r2_effectiveUntil_maxCount_violations"]
            for item in endpoint_cases] != [0, 1, 1]
    ):
        raise SystemExit("CQ-02 multi-endpoint / SHACL contrast differs")
    print("CQ-02 endpoints: two dates can leave one answer or duplicate it; temporary maxCount detects both")

    snapshot_gap = json.loads(run(CH13 / "check_snapshot_context_gap.py", "--check"))
    if (
        snapshot_gap["rdf_graph_unchanged"] is not True
        or snapshot_gap["snapshot_date_triple_in_graph"] is not False
        or snapshot_gap["json_answer_original"] != ["PROC-07@r2"]
        or snapshot_gap["json_answer_shifted"] != ["PROC-07@r1"]
        or snapshot_gap["fixed_rdf_answer_shifted"] != ["PROC-07@r2"]
        or snapshot_gap["bound_rdf_answer_shifted"] != ["PROC-07@r1"]
        or snapshot_gap["source_file_unchanged"] is not True
    ):
        raise SystemExit("Snapshot context / RDF mapping counterexample differs")
    print("Snapshot context: changed source date leaves graph and fixed query unchanged")

    inference = json.loads(run(CH12 / "show_inference.py"))
    if inference["after_owlrl"] != {
        "EQ-17_is_Asset": True,
        "EQ-17_has_WO-04": True,
    } or inference["asset_query"] != {
        "before_owlrl": [],
        "after_owlrl": ["EQ-17", "EQ-18"],
    }:
        raise SystemExit("OWL-RL entailments or the materialized asset query differ")
    print("OWL-RL entailments: 2/2")

    retraction = json.loads(run(CH14 / "check_retraction_materialization.py", "--check"))
    if (
        retraction["original_explicit"] != {
            "WO-04_targets_EQ-17": True,
            "EQ-17_has_WO-04": False,
        }
        or retraction["delete_only_from_old_materialization"] != {
            "WO-04_targets_EQ-17": False,
            "EQ-17_has_WO-04": True,
        }
        or retraction["expand_old_materialization_again"] != {
            "WO-04_targets_EQ-17": True,
            "EQ-17_has_WO-04": True,
        }
        or retraction["rebuild_from_current_explicit"] != {
            "WO-04_targets_EQ-17": False,
            "EQ-17_has_WO-04": False,
        }
        or retraction["rebuild_with_independent_inverse_support"] != {
            "WO-04_targets_EQ-17": True,
            "EQ-17_has_WO-04": True,
        }
        or retraction["original_files_modified"] is not False
    ):
        raise SystemExit("Retraction/materialization support contrast differs")
    print("Retraction/materialization: stale inverse persists; clean rebuild follows current supports")

    relation_path = json.loads(run(CH14 / "check_relation_path.py", "--check"))
    if (
        relation_path["path_query_component_ids"] != ["CMP-17"]
        or relation_path["direct_project_component_ids"] != []
        or relation_path["baseline_after_owlrl"] != {
            "CMP-17_is_Equipment": False,
            "CQ-01_device_ids": ["EQ-17", "EQ-18"],
        }
        or relation_path["mistaken_direct_assertion"] != {
            "triple": "CMP-17 inProject PRJ-01",
            "CQ-01_device_ids_before_owlrl": ["EQ-17", "EQ-18"],
            "CMP-17_is_Equipment_after_owlrl": True,
            "CQ-01_device_ids_after_owlrl": ["CMP-17", "EQ-17", "EQ-18"],
        }
    ):
        raise SystemExit("Relation-path/direct-assertion counterexample differs")
    print("Relation path: component is found by query; false direct edge changes its type and CQ-01")

    negative = json.loads(run(CH14 / "check_negative_assertion.py", "--check"))
    negative_cases = negative["cases"]
    if (
        negative["main_data_changed"] is not False
        or negative["owl_consistency_reasoner_called"] is not False
        or negative["rejected_candidate"]["review_state"] != "rejected"
        or negative["rejected_candidate"]["explicit_negative_in_local_provenance"] is not False
        or list(negative_cases) != [
            "main_snapshot", "hypothetical_negative", "different_revision_positive",
            "same_pair_positive_and_negative",
        ]
        or [case["r2_to_EQ-18_negative_assertions"] for case in negative_cases.values()]
        != [0, 1, 1, 1]
        or [case["r2_to_EQ-18_positive_triple"] for case in negative_cases.values()]
        != [False, False, False, True]
        or negative_cases["different_revision_positive"]["direct_positive_subjects_for_EQ-18"]
        != ["PROC-HYP@r1"]
        or negative_cases["different_revision_positive"]["other_revision_explicitly_different_from_r2"]
        is not True
    ):
        raise SystemExit("Absent/rejected/explicit-negative contrast differs")
    print("Negative assertion contrast: missing, rejected, explicit, and same-pair cases differ")

    model_gap = json.loads(run(CH14 / "check_cq_model_gap.py", "--check"))
    if (
        model_gap["baseline_instance_questions"] != "5/5"
        or model_gap["altered_instance_questions"] != "5/5"
        or model_gap["EQ-17_is_Asset_after_owlrl"] != {
            "baseline": True,
            "altered": False,
        }
    ):
        raise SystemExit("Instance-query/model-axiom counterexample differs")
    print("CQ/model contrast: instance answers stay 5/5; Asset entailment disappears")

    revision_link = json.loads(run(CH11 / "check_revision_link_gap.py", "--check"))
    if (
        revision_link["removed_only_one_triple"] is not True
        or revision_link["fixed_instance_questions"]
        != {"original": "5/5", "without_link": "5/5"}
        or revision_link["cq02_answer"]
        != {"original": ["PROC-07@r2"], "without_link": ["PROC-07@r2"]}
        or revision_link["current_shapes"]["without_link"]["conforms"] is not True
        or revision_link["candidate_link_shape"]["original"]["conforms"] is not True
        or revision_link["candidate_link_shape"]["without_link"] != {
            "conforms": False,
            "violations": 1,
            "focus_nodes": ["PROC-07@r2"],
            "result_paths": ["revisionOf"],
            "constraint_components": ["MinCountConstraintComponent"],
        }
    ):
        raise SystemExit("Revision-document link counterexample differs")
    print("Revision link: CQ-02 and current shapes pass after one deletion; candidate shape catches it")

    applicability = json.loads(run(CH14 / "check_applicability_pattern.py", "--check"))
    scenarios = applicability["scenarios"]
    if (
        applicability["changed_main_case"] is not False
        or [(item["asset"], item["on"]) for item in scenarios] != [
            ("EQ-17", "2026-03-05"),
            ("EQ-18", "2026-03-05"),
            ("EQ-18", "2026-03-12"),
        ]
        or [item["direct_model_agrees"] for item in scenarios] != [True, False, True]
        or [item["qualified_model_agrees"] for item in scenarios] != [True, True, True]
        or [item["expected_revisions"] for item in scenarios] != [
            ["PROC-07@r2"], [], ["PROC-07@r2"]
        ]
        or scenarios[1]["direct_model_matches"] != [
            {"revision": "PROC-07@r2", "effective_from": "2026-03-01"}
        ]
        or scenarios[1]["qualified_model_matches"] != []
        or [row["effective_from"] for row in scenarios[2]["direct_model_matches"]] != [
            "2026-03-01", "2026-03-10"
        ]
        or [row["effective_from"] for row in scenarios[2]["qualified_model_matches"]] != [
            "2026-03-10"
        ]
    ):
        raise SystemExit("Applicability date-pairing counterexample differs")
    print("Qualified applicability: direct dates mispair; relation records select correctly")

    mapping = json.loads(run(CH12 / "check_mapping_strength.py", "--check"))
    mapping_cases = mapping["cases"]
    if (
        mapping["main_ontology_changed"] is not False
        or mapping["external_prov_ontology_loaded"] is not False
        or mapping["mapping_published"] is not False
        or mapping["author_intended_review_is_maintenance"] is not False
        or list(mapping_cases) != ["none", "subclass", "equivalent"]
        or any(name != case["mapping_axiom"] for name, case in mapping_cases.items())
        or any(
            any(case["before_owlrl"].values())
            for case in mapping_cases.values()
        )
        or [
            mapping_cases[name]["after_owlrl"]
            for name in ("none", "subclass", "equivalent")
        ] != [
            {"maintenance_is_prov_activity": False, "review_is_maintenance_event": False},
            {"maintenance_is_prov_activity": True, "review_is_maintenance_event": False},
            {"maintenance_is_prov_activity": True, "review_is_maintenance_event": True},
        ]
    ):
        raise SystemExit("Class-mapping strength counterexample differs")
    print("Class mapping strength: subclass is one-way; equivalence also types review as maintenance")

    witnesses = json.loads(run(CH12 / "check_separate_witnesses.py", "--check"))
    witness_cases = witnesses["cases"]
    if (
        witnesses["external_iof_ontology_loaded"] is not False
        or witnesses["main_ontology_or_data_changed"] is not False
        or list(witness_cases) != ["same_process", "separate_processes", "missing_input"]
        or [case["demo_class_type_after_owlrl"] for case in witness_cases.values()]
        != [True, True, False]
        or [
            case["finite_interpretation"]["shared_witness_condition_satisfied"]
            for case in witness_cases.values()
        ] != [True, False, False]
        or witness_cases["separate_processes"]["processes_explicitly_different"]
        is not True
    ):
        raise SystemExit("Separate-witness/OWL-class contrast differs")
    print("Separate witnesses: split processes satisfy the demo OWL class, not a shared witness")

    skos = json.loads(run(CH12 / "check_skos_boundary.py", "--check"))
    if (
        skos["main_case_changed"] is not False
        or skos["external_vocabulary_axioms_loaded"] is not False
        or skos["direct_broader_to_top_asserted"] is not False
        or skos["broader_path_resources"] != ["SKOS-INDEX-1", "SKOS-PROC-07-r2"]
        or skos["before_owlrl"] != {
            "revision_is_engineering_document": False,
            "index_is_engineering_document": False,
        }
        or skos["after_owlrl"] != {
            "revision_is_engineering_document": True,
            "index_is_engineering_document": False,
        }
    ):
        raise SystemExit("SKOS subject-indexing/class-typing contrast differs")
    print("SKOS topic path finds both resources; OWL subclass types only the revision")

    imports = json.loads(run(CH12 / "import_demo" / "verify_imports.py"))
    if (
        imports["loaded_documents"] != ["application", "extension", "core"]
        or imports["EQ-17_is_Asset"] != {
            "entry_only_after_owlrl": False,
            "closure_before_owlrl": False,
            "closure_after_owlrl": True,
        }
        or imports["missing_import_rejected"] is not True
    ):
        raise SystemExit("Local OWL import-closure experiment differs from expected")
    print("Local OWL import closure: 3 documents; missing import rejected")

    import_lock = json.loads(run(CH12 / "import_demo" / "verify_import_lock.py", "--check"))
    if (
        import_lock["pinned_documents"] != 3
        or import_lock["changed_file_kept_version_header"] is not True
        or import_lock["changed_file_kept_byte_length"] is not True
        or import_lock["changed_file_kept_triple_count"] is not True
        or import_lock["closure_kept_triple_count"] is not True
        or import_lock["EQ-17_is_Asset_after_content_drift"] is not False
        or import_lock["changed_content_rejected"] is not True
    ):
        raise SystemExit("Local OWL import content-lock counterexample differs")
    print("Local OWL import lock: 3 documents; same-version content drift rejected")

    validation = json.loads(run(CH14 / "validate_shapes.py"))
    if {key: item["conforms"] for key, item in validation.items()} != {
        "valid-base": True,
        "missing-target": False,
        "wrong-target-type": False,
        "repaired-target": True,
    }:
        raise SystemExit("SHACL scenario outcomes differ from expected")
    print("SHACL scenarios: 4/4")

    status_scope = json.loads(run(CH14 / "check_work_order_status_scope.py", "--check"))
    expected_status_result = {
        "conforms": False,
        "violation_count": 1,
        "focus": "WO-STATUS-SCOPE",
        "constraint": "MinCountConstraintComponent",
    }
    if (
        status_scope["cases"] != {"open": expected_status_result, "closed": expected_status_result}
        or status_scope["status_filtered_policy_implemented"] is not False
    ):
        raise SystemExit("The WorkOrder shape's status scope differs")
    print("SHACL status scope: open and closed orders without targets both fail")

    conditional = json.loads(run(CH14 / "check_conditional_work_order.py", "--check"))
    if (
        conditional["published_shape_changed"] is not False
        or {name: item["conforms"] for name, item in conditional["cases"].items()}
        != {
            "open_missing_target": False,
            "closed_missing_target": True,
            "open_valid_target": True,
            "closed_wrong_target": False,
            "missing_status_valid_target": False,
            "unknown_status_valid_target": False,
        }
        or conditional["cases"]["open_missing_target"]["violations"] != [["OrConstraintComponent", None]]
        or conditional["cases"]["closed_wrong_target"]["violations"] != [["ClassConstraintComponent", "targetsAsset"]]
        or conditional["cases"]["missing_status_valid_target"]["violations"] != [["MinCountConstraintComponent", "status"]]
        or conditional["cases"]["unknown_status_valid_target"]["violations"] != [["InConstraintComponent", "status"]]
    ):
        raise SystemExit("The isolated conditional WorkOrder shape differs")
    print("SHACL conditional policy: six isolated status and target cases match")

    functional = json.loads(run(CH14 / "check_functional_vs_max_count.py", "--check"))
    functional_cases = functional["cases"]
    if (
        functional["main_ontology_changed"] is not False
        or functional["shacl_inference"] != "none"
        or list(functional_cases) != [
            "one_target", "two_targets_no_functional",
            "two_targets_functional", "two_targets_functional_different",
        ]
        or [item["shacl_unexpanded"]["WO-04_maxCount_violations"] for item in functional_cases.values()]
        != [0, 1, 1, 1]
        or [item["owlrl"]["EQ-17_sameAs_EQ-18_inferred"] for item in functional_cases.values()]
        != [False, False, True, True]
        or [item["owlrl"]["sameAs_differentFrom_diagnostic"] for item in functional_cases.values()]
        != [False, False, False, True]
    ):
        raise SystemExit("OWL functionality / SHACL maxCount contrast differs")
    print("Functional-property contrast: OWL entails sameAs; raw SHACL flags two values")

    subclass = json.loads(run(CH14 / "check_shacl_subclass.py", "--check"))
    if (
        subclass["inference"] != "none"
        or subclass["extra_ontology_graph"] is not False
        or [subclass["class_constraint"][place]["conforms"] for place in (
            "no_subclass", "data_graph", "shapes_graph_only"
        )] != [False, True, False]
        or [subclass["target_class"][place]["conforms"] for place in (
            "no_subclass", "data_graph", "shapes_graph_only"
        )] != [True, False, True]
        or any(
            case["direct_parent_type_in_input"]
            for cases in (subclass["class_constraint"], subclass["target_class"])
            for case in cases.values()
        )
    ):
        raise SystemExit("SHACL subclass-path contrast differs from expected")
    print("SHACL subclass paths: data-graph edges apply without pre-inference")

    mode_comparison = json.loads(run(CH14 / "compare_validation_modes.py", "--check"))
    if (
        mode_comparison["direct_query_targets"] != ["CMP-17"]
        or mode_comparison["explicit_CMP-17_is_Equipment"] is not False
        or mode_comparison["rdfs_entails_CMP-17_is_Equipment"] is not True
        or mode_comparison["without_inference"] != {
            "conforms": False,
            "violations": 1,
            "wrong_target_class_violation": True,
        }
        or mode_comparison["with_rdfs_inference"] != {
            "conforms": True,
            "violations": 0,
            "wrong_target_class_violation": False,
        }
    ):
        raise SystemExit("SHACL inference-mode contrast differs from expected")
    print("SHACL inference-mode contrast: no inference rejects; RDFS inference passes")

    instance_scope = json.loads(run(CH14 / "check_ontology_instance_scope.py", "--check"))
    scope_cases = instance_scope["cases"]
    if (
        instance_scope["inference"] != "none"
        or instance_scope["starting_graphs_unchanged"] is not True
        or [scope_cases[name]["conforms"] for name in (
            "ordinary_type_in_ontology_only",
            "ordinary_type_in_data",
            "named_individual_in_ontology",
        )] != [False, True, True]
        or scope_cases["ordinary_type_in_ontology_only"]["violations"] != [
            {
                "focus": "WO-ONT-REF",
                "path": "targetsAsset",
                "constraint": "ClassConstraintComponent",
            }
        ]
    ):
        raise SystemExit("Extra-ontology instance-scope contrast differs from expected")
    print("SHACL ontology input: ordinary instance typing is skipped; data or named individual passes")

    disjoint = json.loads(run(CH14 / "check_disjointness_contrast.py", "--check"))
    cases = disjoint["cases"]
    if (
        disjoint["main_ontology_changed"] is not False
        or [cases[name]["owlrl_error_messages"] for name in (
            "clean_without_disjointness",
            "wrong_without_disjointness",
            "clean_with_disjointness",
            "wrong_with_disjointness",
        )] != [0, 0, 0, 1]
        or cases["wrong_with_disjointness"]["CMP-17_Equipment_after_owlrl"] is not True
        or cases["wrong_with_disjointness"]["error_identifies_CMP-17_and_both_classes"] is not True
    ):
        raise SystemExit("Temporary disjointness contrast differs")
    print("Disjointness contrast: only wrong target plus temporary axiom reports a conflict")


if __name__ == "__main__":
    main()
