"""Compare deterministic text retrieval with structured-ID assisted retrieval.

This is context selection only; no LLM, embedding model, or answer generation.
"""

from __future__ import annotations

import argparse
import json
import math
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[3]
ONTOLOGY = ROOT / "examples" / "shared" / "ontology"
SPARQL = ROOT / "examples" / "03-formalization" / "ch13-sparql"
TOKEN = re.compile(r"[A-Za-z0-9]+(?:[-@][A-Za-z0-9]+)*|[\u4e00-\u9fff]")
EXACT_ID_OR_DATE = re.compile(r"[a-z0-9]+(?:[-@][a-z0-9]+)*")


def features(value: str) -> set[str]:
    tokens = TOKEN.findall(value.lower())
    return set(tokens) | {left + right for left, right in zip(tokens, tokens[1:])}


def lexical_rank(question: str, chunks: list[dict], *, exact_token_weight: int = 1) -> list[str]:
    if exact_token_weight < 1:
        raise ValueError("Exact-token weight must be positive")
    text_features = {item["id"]: features(item["text"]) for item in chunks}
    document_frequency: Counter[str] = Counter()
    for terms in text_features.values():
        document_frequency.update(terms)
    query_terms = features(question)
    size = len(chunks)

    def score(item: dict) -> float:
        terms = text_features[item["id"]]
        overlap = query_terms & terms
        return sum(
            (math.log((size + 1) / (document_frequency[t] + 1)) + 1)
            * (exact_token_weight if EXACT_ID_OR_DATE.fullmatch(t) and any(char.isdigit() for char in t) else 1)
            for t in overlap
        ) / math.sqrt(len(terms))

    return [item["id"] for item in sorted(chunks, key=lambda item: (-score(item), item["id"]))]


def structured_rank(answer: list, question: str, chunks: list[dict]) -> list[str]:
    ids: set[str] = set()
    for item in answer:
        if isinstance(item, dict):
            ids.update(str(value) for value in item.values())
        else:
            ids.add(str(item))
    if not ids:
        return []
    candidates = [item for item in chunks if item["current"] and ids.intersection(item["entity_ids"])]
    lexical_order = lexical_rank(question, chunks)
    lexical_position = {chunk_id: index for index, chunk_id in enumerate(lexical_order)}
    candidates.sort(
        key=lambda item: (
            -len(ids.intersection(item["entity_ids"])),
            lexical_position[item["id"]],
            item["id"],
        )
    )
    return [item["id"] for item in candidates]


def evaluate() -> dict:
    corpus = json.loads((HERE / "corpus.json").read_text(encoding="utf-8"))
    fixture = json.loads((HERE / "questions.json").read_text(encoding="utf-8"))
    if corpus.get("synthetic") is not True or fixture["fixed_snapshot"] != "2026-03-05":
        raise ValueError("Unexpected dataset provenance or snapshot")
    chunks = corpus["chunks"]
    questions = fixture["questions"]
    if len({item["id"] for item in chunks}) != len(chunks):
        raise ValueError("Chunk IDs must be unique")
    known_ids = {item["id"] for item in chunks}
    for item in questions:
        if not set(item["gold_evidence_ids"]).issubset(known_ids):
            raise ValueError(f"Unknown gold evidence ID: {item['key']}")

    answers = json.loads(subprocess.check_output(
        [sys.executable, str(SPARQL / "run_queries.py")], text=True
    ))
    expected_answers = json.loads((ROOT / "examples" / "shared" / "case" / "expected-answers.json").read_text(encoding="utf-8"))
    if answers != expected_answers:
        raise ValueError("Structured answers differ from the fixed case answers")

    top_k = fixture["top_k"]
    results = []
    for item in questions:
        key = item["key"]
        lexical = lexical_rank(item["question"], chunks)[:top_k]
        exact_weighted = lexical_rank(item["question"], chunks, exact_token_weight=2)[:top_k]
        structured = structured_rank(answers[key], item["question"], chunks)[:top_k]
        gold = set(item["gold_evidence_ids"])
        results.append({
            "key": key,
            "gold": sorted(gold),
            "text_top1": lexical,
            "text_exact_weighted_top1": exact_weighted,
            "structured_top1": structured,
            "text_has_gold": bool(gold.intersection(lexical)) if gold else None,
            "text_exact_weighted_has_gold": bool(gold.intersection(exact_weighted)) if gold else None,
            "structured_has_gold": bool(gold.intersection(structured)) if gold else None,
        })
    positives = [item for item in results if item["gold"]]
    no_gold_questions = [item for item in results if not item["gold"]]
    if len(no_gold_questions) != 1:
        raise ValueError("The fixed evaluation set must contain exactly one question without gold evidence")
    no_gold = no_gold_questions[0]
    if answers[no_gold["key"]]:
        raise ValueError("The question without gold evidence has a structured answer")
    return {
        "settings": "9 synthetic chunks; five fixed questions; top_k=1; exploratory post-hoc exact ID/date token weight=2; no LLM or embeddings",
        "results": results,
        "summary": {
            "positive_questions": len(positives),
            "text_evidence_hits": sum(item["text_has_gold"] for item in positives),
            "text_exact_weighted_evidence_hits": sum(item["text_exact_weighted_has_gold"] for item in positives),
            "structured_evidence_hits": sum(item["structured_has_gold"] for item in positives),
            "empty_question_text_returns_chunks": len(no_gold["text_top1"]),
            "empty_question_text_exact_weighted_returns_chunks": len(no_gold["text_exact_weighted_top1"]),
            "empty_question_structured_returns_chunks": len(no_gold["structured_top1"]),
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare with saved results")
    args = parser.parse_args()
    result = evaluate()
    if args.check:
        saved = json.loads((HERE / "results.json").read_text(encoding="utf-8"))
        if saved != result:
            raise SystemExit("Retrieval result differs from saved report")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
