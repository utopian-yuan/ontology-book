"""Show synthetic scope mistakes: late filtering, graph leakage, stale ACL metadata.

This is a fixed teaching overlay, not authentication or an ACL implementation.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

from evaluate import lexical_rank, structured_rank


HERE = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[3]
ONTOLOGY = ROOT / "examples" / "shared" / "ontology"
SPARQL = ROOT / "examples" / "03-formalization" / "ch13-sparql"


def visible_chunks(chunks: list[dict], allowed: set[str]) -> list[dict]:
    return [chunk for chunk in chunks if chunk["id"] in allowed]


def report() -> dict:
    corpus = json.loads((HERE / "corpus.json").read_text(encoding="utf-8"))
    fixture = json.loads((HERE / "questions.json").read_text(encoding="utf-8"))
    policy = json.loads((HERE / "access-scenarios.json").read_text(encoding="utf-8"))
    if (
        corpus.get("synthetic") is not True
        or policy.get("synthetic") is not True
        or policy["fixed_snapshot"] != fixture["fixed_snapshot"]
        or fixture["top_k"] != 1
    ):
        raise ValueError("Access exercise must use the fixed synthetic top-1 case")

    key = policy["question_key"]
    question = next((item["question"] for item in fixture["questions"] if item["key"] == key), None)
    if question is None:
        raise ValueError("Unknown teaching question")
    chunks = corpus["chunks"]
    known_ids = {chunk["id"] for chunk in chunks}
    if len(known_ids) != len(chunks):
        raise ValueError("Chunk IDs must be unique")

    profiles = policy["profiles"]
    if set(profiles) != {"A", "B"}:
        raise ValueError("Expected the two reviewed teaching profiles")
    for name, profile in profiles.items():
        allowed = profile["visible_chunk_ids"]
        if len(allowed) != len(set(allowed)) or not set(allowed).issubset(known_ids):
            raise ValueError(f"Invalid visible chunk list for {name}")
        if not isinstance(profile["current_fact_query_allowed"], bool):
            raise ValueError(f"Invalid graph-query decision for {name}")

    answers = json.loads(subprocess.check_output(
        [sys.executable, str(SPARQL / "run_queries.py")], text=True
    ))
    raw_answer = answers[key]
    if raw_answer != ["PROC-07@r2"]:
        raise ValueError("Teaching graph answer has changed")

    a = profiles["A"]
    a_chunks = visible_chunks(chunks, set(a["visible_chunk_ids"]))
    unfiltered_top1 = lexical_rank(question, chunks)[:1]
    post_top1_filter = [chunk_id for chunk_id in unfiltered_top1 if chunk_id in a["visible_chunk_ids"]]
    prefilter_top1 = lexical_rank(question, a_chunks)[:1]
    a_graph = raw_answer if a["current_fact_query_allowed"] else []
    a_structured = structured_rank(a_graph, question, a_chunks)[:1]

    b = profiles["B"]
    b_chunks = visible_chunks(chunks, set(b["visible_chunk_ids"]))
    b_graph = raw_answer if b["current_fact_query_allowed"] else []
    b_structured = structured_rank(b_graph, question, b_chunks)[:1]

    revocation = policy["revocation_without_acl_sync"]
    if revocation["profile"] != "A" or revocation["revoked_chunk_id"] != "K03":
        raise ValueError("Unexpected revocation teaching case")
    source_visible_after = set(revocation["source_visible_chunk_ids_after_revocation"])
    indexed_acl_copy_before_sync = set(a["visible_chunk_ids"])
    if source_visible_after != indexed_acl_copy_before_sync - {revocation["revoked_chunk_id"]}:
        raise ValueError("The revocation case must change only K03 source visibility")
    source_current_chunks = visible_chunks(chunks, source_visible_after)
    stale_index_chunks = visible_chunks(chunks, indexed_acl_copy_before_sync)
    stale_index_top1 = structured_rank(a_graph, question, stale_index_chunks)[:1]
    current_source_top1 = structured_rank(a_graph, question, source_current_chunks)[:1]
    result = {
        "synthetic": True,
        "question_key": key,
        "A": {
            "unfiltered_text_top1": unfiltered_top1,
            "filter_after_top1": post_top1_filter,
            "filter_before_top1": prefilter_top1,
            "authorized_graph_answer": a_graph,
            "authorized_structured_top1": a_structured,
        },
        "B": {
            "visible_text_top1": lexical_rank(question, b_chunks)[:1],
            "unsafe_unscoped_graph_answer_for_internal_comparison": raw_answer,
            "authorized_graph_answer": b_graph,
            "authorized_structured_top1": b_structured,
            "answer_status": "insufficient_visible_evidence",
        },
        "revocation_without_acl_sync": {
            "source_can_read_revoked_chunk": revocation["revoked_chunk_id"] in source_visible_after,
            "stale_index_acl_still_allows_chunk": revocation["revoked_chunk_id"] in indexed_acl_copy_before_sync,
            "stale_index_top1_for_internal_comparison": stale_index_top1,
            "current_source_scope_top1": current_source_top1,
            "would_be_top1_after_acl_sync": current_source_top1,
            "acl_sync_performed": False,
        },
        "authentication_tested": False,
        "source_acl_sync_tested": False,
        "real_graph_permission_tested": False,
    }
    if (
        result["A"]["unfiltered_text_top1"] != ["K09"]
        or result["A"]["filter_after_top1"] != []
        or result["A"]["filter_before_top1"] != ["K03"]
        or result["A"]["authorized_structured_top1"] != ["K03"]
        or result["B"]["visible_text_top1"] != ["K09"]
        or result["B"]["authorized_graph_answer"] != []
        or result["B"]["authorized_structured_top1"] != []
        or result["revocation_without_acl_sync"]["source_can_read_revoked_chunk"]
        or not result["revocation_without_acl_sync"]["stale_index_acl_still_allows_chunk"]
        or result["revocation_without_acl_sync"]["stale_index_top1_for_internal_comparison"] != ["K03"]
        or result["revocation_without_acl_sync"]["current_source_scope_top1"] != []
    ):
        raise ValueError("The permission-scope counterexamples no longer hold")
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare with the saved report")
    args = parser.parse_args()
    result = report()
    if args.check:
        saved = json.loads((HERE / "access-scope-results.json").read_text(encoding="utf-8"))
        if saved != result:
            raise SystemExit("Access-scope report differs from the saved result")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
