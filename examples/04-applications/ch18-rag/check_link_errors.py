"""Show how wrong chunk-entity links change fixed synthetic retrieval.

The graph answer and original text stay unchanged. Only copied, author-written
entity_ids are perturbed; this is not an entity-linking model evaluation.
"""

from __future__ import annotations

import argparse
import copy
import json
import sys
from pathlib import Path

from evaluate import lexical_rank, structured_rank


HERE = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[3]
EXAMPLES = ROOT / "examples"
sys.path.insert(0, str(EXAMPLES / "03-formalization" / "ch13-sparql"))
from run_queries import run as run_queries  # noqa: E402

RESULT = HERE / "link-error-results.json"
QUESTION_KEY = "CQ-02_effective_procedures"
ANSWER_ID = "PROC-07@r2"
WRONG_ID = "PROC-07@r3"


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def find_chunk(chunks: list[dict], chunk_id: str) -> dict:
    matches = [chunk for chunk in chunks if chunk["id"] == chunk_id]
    if len(matches) != 1:
        raise ValueError(f"Expected one {chunk_id} chunk")
    return matches[0]


def run() -> dict:
    corpus = read_json(HERE / "corpus.json")
    questions = read_json(HERE / "questions.json")
    if corpus.get("synthetic") is not True or questions["fixed_snapshot"] != "2026-03-05":
        raise ValueError("The link-error exercise needs the fixed synthetic snapshot")
    chunks = corpus["chunks"]
    question = next(item for item in questions["questions"] if item["key"] == QUESTION_KEY)
    answer = run_queries()[QUESTION_KEY]
    if answer != [ANSWER_ID] or question["gold_evidence_ids"] != ["K03"] or questions["top_k"] != 1:
        raise ValueError("The link-error exercise assumptions changed")
    k03 = find_chunk(chunks, "K03")
    k09 = find_chunk(chunks, "K09")
    if k03["entity_ids"].count(ANSWER_ID) != 1 or k09["entity_ids"].count(WRONG_ID) != 1:
        raise ValueError("The original teaching annotations changed")

    baseline = structured_rank(answer, question["question"], chunks)[:1]
    lexical = lexical_rank(question["question"], chunks)[:1]

    missing = copy.deepcopy(chunks)
    missing_k03 = find_chunk(missing, "K03")
    missing_k03["entity_ids"].remove(ANSWER_ID)
    missing_k03["entity_ids"].append(WRONG_ID)
    missing_result = structured_rank(answer, question["question"], missing)[:1]

    false_link = copy.deepcopy(chunks)
    false_k09 = find_chunk(false_link, "K09")
    false_k09["entity_ids"].remove(WRONG_ID)
    false_k09["entity_ids"].append(ANSWER_ID)
    false_result = structured_rank(answer, question["question"], false_link)[:1]
    if (
        baseline != ["K03"] or lexical != ["K09"]
        or missing_result != [] or false_result != ["K09"]
        or missing_k03["text"] != k03["text"] or false_k09["text"] != k09["text"]
    ):
        raise ValueError("Observed rankings differ from the intended counterexamples")

    return {
        "synthetic": True,
        "question_key": QUESTION_KEY,
        "graph_answer_unchanged": answer,
        "gold_evidence_ids": question["gold_evidence_ids"],
        "baseline": {"text_top1": lexical, "structured_top1": baseline},
        "missing_link": {
            "changed_chunk": "K03",
            "annotation_changed_from": ANSWER_ID,
            "annotation_changed_to": WRONG_ID,
            "structured_top1": missing_result,
        },
        "false_link": {
            "changed_chunk": "K09",
            "annotation_changed_from": WRONG_ID,
            "annotation_changed_to": ANSWER_ID,
            "structured_top1": false_result,
        },
        "scope": "Only copied entity_ids change; original text, RDF graph and saved corpus stay unchanged. Gold evidence is author-labeled, not automatically judged.",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare with the saved counterfactual report")
    parser.add_argument("--write", action="store_true", help="save the reviewed counterfactual report")
    args = parser.parse_args()
    if args.check and args.write:
        parser.error("--check and --write are mutually exclusive")
    report = run()
    if args.check and read_json(RESULT) != report:
        raise SystemExit("Link-error report differs from the saved result")
    output = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    if args.write:
        temporary = RESULT.with_suffix(".json.tmp")
        temporary.write_text(output, encoding="utf-8")
        temporary.replace(RESULT)
    print(output, end="")


if __name__ == "__main__":
    main()
