"""Prepare paired prompts and optionally run them against a local Ollama model.

The prepared plan is deterministic. A live run requires a separately installed
local model and is not part of the book's checked-in result claims.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import URLError
from urllib.request import ProxyHandler, Request, build_opener

from evaluate import evaluate


HERE = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[3]
OLLAMA_BASE = "http://127.0.0.1:11434"
LOCAL_OPENER = build_opener(ProxyHandler({}))
SYSTEM_PROMPT = (
    "你是本书合成案例的问答助手，只能依据本次提供的结构化查询结果和文本片段回答。"
    "Q 表示本题在指定快照中的结构化查询结果；K 开头的 ID 表示给出的教学文本片段。"
    "Q 不是文档原文，片段也不自动证明现实世界的事实。"
    "若证据不足、互相冲突或只涉及别的对象，明确弃答或限定结论。"
    "查询返回空列表只能表述为当前图未记录，不能说现实中不存在。"
    "用简短中文回答，并把每条事实声明单列到 claims，用本次允许的 Q 或 K ID 标明依据。"
    "只输出符合给定 JSON 结构的对象。"
)
OUTPUT_SCHEMA = {
    "type": "object",
    "properties": {
        "answer": {"type": "string"},
        "abstain": {"type": "boolean"},
        "uncertainty": {"type": "string"},
        "claims": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "text": {"type": "string"},
                    "evidence_refs": {"type": "array", "items": {"type": "string"}},
                },
                "required": ["text", "evidence_refs"],
                "additionalProperties": False,
            },
        },
    },
    "required": ["answer", "abstain", "uncertainty", "claims"],
    "additionalProperties": False,
}
INPUT_FILES = [
    HERE / "corpus.json",
    HERE / "questions.json",
    HERE / "results.json",
    ROOT / "examples" / "shared" / "ontology" / "data.ttl",
    *sorted((ROOT / "examples" / "03-formalization" / "ch13-sparql" / "queries").glob("cq*.rq")),
]


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def prepare() -> dict:
    selection = evaluate()
    saved = json.loads((HERE / "results.json").read_text(encoding="utf-8"))
    if selection != saved:
        raise ValueError("Run the retrieval check before preparing generation prompts")
    corpus = json.loads((HERE / "corpus.json").read_text(encoding="utf-8"))
    fixture = json.loads((HERE / "questions.json").read_text(encoding="utf-8"))
    chunks = {chunk["id"]: chunk for chunk in corpus["chunks"]}
    answers = json.loads(subprocess.check_output(
        [sys.executable, str(ROOT / "examples" / "03-formalization" / "ch13-sparql" / "run_queries.py")],
        text=True,
        cwd=ROOT,
    ))
    selected = {item["key"]: item for item in selection["results"]}
    jobs = []
    for index, question in enumerate(fixture["questions"]):
        key = question["key"]
        for route in (("text", "structured") if index % 2 == 0 else ("structured", "text")):
            chunk_ids = selected[key][f"{route}_top1"]
            query_ran = route == "structured"
            allowed_refs = (["Q"] if query_ran else []) + chunk_ids
            supplied = {
                "question": question["question"],
                "snapshot_date": fixture["fixed_snapshot"],
                "allowed_evidence_refs": allowed_refs,
                "structured_query": {
                    "ran": query_ran,
                    "rows": answers[key] if query_ran else None,
                },
                "text_chunks": [
                    {"id": chunk_id, "text": chunks[chunk_id]["text"]}
                    for chunk_id in chunk_ids
                ],
            }
            jobs.append({
                "job_id": f"{key}:{route}",
                "question_key": key,
                "route": route,
                "allowed_evidence_refs": allowed_refs,
                "messages": [
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": json.dumps(supplied, ensure_ascii=False, sort_keys=True)},
                ],
            })
    return {
        "synthetic": True,
        "status": "prepared_only",
        "routes": ["text", "structured"],
        "query_count": len(fixture["questions"]),
        "job_count": len(jobs),
        "top_k": fixture["top_k"],
        "prompt_sha256": hashlib.sha256(SYSTEM_PROMPT.encode("utf-8")).hexdigest(),
        "input_sha256": {str(path.relative_to(ROOT)): sha256_file(path) for path in INPUT_FILES},
        "output_schema": OUTPUT_SCHEMA,
        "jobs": jobs,
    }


def request_json(path: str, payload: dict | None = None) -> dict:
    body = None if payload is None else json.dumps(payload, ensure_ascii=False).encode("utf-8")
    request = Request(
        OLLAMA_BASE + path,
        data=body,
        headers={"Content-Type": "application/json"},
        method="GET" if payload is None else "POST",
    )
    try:
        with LOCAL_OPENER.open(request, timeout=180) as response:
            result = json.load(response)
    except URLError as exc:
        raise RuntimeError(f"Cannot reach the local Ollama API at {OLLAMA_BASE}{path}") from exc
    if not isinstance(result, dict):
        raise ValueError(f"Unexpected Ollama response from {path}")
    return result


def model_metadata(name: str) -> dict:
    models = request_json("/api/tags").get("models")
    if not isinstance(models, list):
        raise ValueError("Ollama did not return a model list")
    matches = [item for item in models if isinstance(item, dict) and item.get("name") == name]
    if len(matches) != 1 or not isinstance(matches[0].get("digest"), str):
        raise ValueError("Pass an exact installed model name from /api/tags, including its tag")
    return {"requested_name": name, "digest": matches[0]["digest"]}


def inspect_answer(content: str, allowed_refs: list[str]) -> dict:
    try:
        answer = json.loads(content)
    except json.JSONDecodeError as exc:
        return {"json_valid": False, "schema_valid": False, "error": str(exc)}
    if not isinstance(answer, dict) or set(answer) != {"answer", "abstain", "uncertainty", "claims"}:
        return {"json_valid": True, "schema_valid": False, "error": "Top-level fields differ"}
    if not isinstance(answer["answer"], str) or not isinstance(answer["abstain"], bool) or not isinstance(answer["uncertainty"], str) or not isinstance(answer["claims"], list):
        return {"json_valid": True, "schema_valid": False, "error": "Top-level value types differ"}
    refs = []
    uncited_claims = 0
    for claim in answer["claims"]:
        if not isinstance(claim, dict) or set(claim) != {"text", "evidence_refs"} or not isinstance(claim["text"], str) or not isinstance(claim["evidence_refs"], list) or any(not isinstance(ref, str) for ref in claim["evidence_refs"]):
            return {"json_valid": True, "schema_valid": False, "error": "Claim fields or types differ"}
        if not claim["evidence_refs"]:
            uncited_claims += 1
        refs.extend(claim["evidence_refs"])
    unknown = sorted(set(refs) - set(allowed_refs))
    return {
        "json_valid": True,
        "schema_valid": True,
        "pointer_valid": not unknown,
        "unknown_evidence_refs": unknown,
        "uncited_claims": uncited_claims,
        "semantic_support_checked": False,
    }


def write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temporary.replace(path)


def check_plan(plan: dict) -> dict:
    by_job = {job["job_id"]: job for job in plan["jobs"]}
    if plan["query_count"] != 5 or plan["job_count"] != 10 or len(by_job) != 10 or plan["top_k"] != 1:
        raise ValueError("Generation plan must pair both routes for all five fixed questions")
    expected_refs = {
        "CQ-02_effective_procedures:text": ["K09"],
        "CQ-02_effective_procedures:structured": ["Q", "K03"],
        "CQ-04_recorded_procedures_for_EQ-18:text": ["K09"],
        "CQ-04_recorded_procedures_for_EQ-18:structured": ["Q"],
    }
    for key, refs in expected_refs.items():
        if by_job[key]["allowed_evidence_refs"] != refs:
            raise ValueError(f"Expected evidence references changed for {key}")
    for job in plan["jobs"]:
        supplied = json.loads(job["messages"][1]["content"])
        if supplied["allowed_evidence_refs"] != job["allowed_evidence_refs"]:
            raise ValueError(f"Prompt and job reference lists differ for {job['job_id']}")
        if supplied["structured_query"]["ran"] != (job["route"] == "structured"):
            raise ValueError(f"Query execution flag differs for {job['job_id']}")
    return {
        "synthetic": True,
        "status": "prompt_plan_checked_no_model_called",
        "question_count": plan["query_count"],
        "job_count": plan["job_count"],
        "cq02_text_refs": by_job["CQ-02_effective_procedures:text"]["allowed_evidence_refs"],
        "cq02_structured_refs": by_job["CQ-02_effective_procedures:structured"]["allowed_evidence_refs"],
        "cq04_structured_rows": json.loads(by_job["CQ-04_recorded_procedures_for_EQ-18:structured"]["messages"][1]["content"])["structured_query"]["rows"],
    }


def run_live(plan: dict, model_name: str, output: Path) -> str:
    try:
        model = model_metadata(model_name)
    except (RuntimeError, ValueError) as exc:
        raise SystemExit(f"Cannot start local model trial: {exc}") from exc
    trial = {
        "synthetic": True,
        "status": "running",
        "started_at_utc": datetime.now(timezone.utc).isoformat(),
        "model": model,
        "settings": {"api": "/api/chat", "stream": False, "temperature": 0},
        "plan": plan,
        "calls": [],
    }
    write_json(output, trial)
    for job in plan["jobs"]:
        payload = {
            "model": model_name,
            "messages": job["messages"],
            "format": OUTPUT_SCHEMA,
            "stream": False,
            "options": {"temperature": 0},
        }
        try:
            started = time.monotonic()
            response = request_json("/api/chat", payload)
            elapsed_ms = round((time.monotonic() - started) * 1000)
            message = response.get("message")
            if response.get("done") is not True or not isinstance(message, dict) or not isinstance(message.get("content"), str):
                raise ValueError("Ollama returned an incomplete or malformed chat response")
            if response.get("model") != model_name:
                raise ValueError("Ollama reported a different model name than requested")
            content = message["content"]
            trial["calls"].append({
                "job_id": job["job_id"],
                "reported_model": response.get("model"),
                "created_at": response.get("created_at"),
                "done_reason": response.get("done_reason"),
                "elapsed_ms": elapsed_ms,
                "total_duration_ns": response.get("total_duration"),
                "prompt_tokens": response.get("prompt_eval_count"),
                "output_tokens": response.get("eval_count"),
                "raw_content": content,
                "checks": inspect_answer(content, job["allowed_evidence_refs"]),
            })
            write_json(output, trial)
        except Exception as exc:
            trial["status"] = "incomplete"
            trial["failure"] = {"job_id": job["job_id"], "type": type(exc).__name__, "message": str(exc)}
            write_json(output, trial)
            raise SystemExit(f"Generation stopped at {job['job_id']}; partial record saved to {output}") from exc
    try:
        trial["model"]["digest_after"] = model_metadata(model_name)["digest"]
    except (RuntimeError, ValueError) as exc:
        trial["status"] = "incomplete"
        trial["failure"] = {"type": type(exc).__name__, "message": "Could not verify model digest after generation"}
        write_json(output, trial)
        raise SystemExit(f"Generation finished, but model identity could not be rechecked; see {output}") from exc
    trial["status"] = (
        "completed_unreviewed"
        if trial["model"]["digest_after"] == model["digest"]
        else "completed_unreviewed_model_changed"
    )
    trial["finished_at_utc"] = datetime.now(timezone.utc).isoformat()
    write_json(output, trial)
    return trial["status"]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true", help="check prompt-plan invariants without a model")
    mode.add_argument("--prepare", action="store_true", help="write prompts without calling a model")
    mode.add_argument("--run", action="store_true", help="call a locally installed Ollama model")
    parser.add_argument("--model", help="exact installed Ollama model name, including tag, for --run")
    parser.add_argument("--output", type=Path, help="JSON output path outside tracked book files")
    args = parser.parse_args()
    if args.run and not args.model:
        parser.error("--run requires --model")
    if not args.run and args.model:
        parser.error("--model is only used with --run")
    if args.check and args.output:
        parser.error("--check does not write an output file")
    if not args.check and not args.output:
        parser.error("--prepare and --run require --output")
    if args.output and args.output.exists():
        parser.error("--output must name a new file, so an earlier run cannot be overwritten")
    plan = prepare()
    if args.check:
        print(json.dumps(check_plan(plan), ensure_ascii=False, indent=2))
    elif args.prepare:
        write_json(args.output, plan)
        print(f"Prepared {plan['job_count']} prompts in {args.output}; no model was called")
    else:
        status = run_live(plan, args.model, args.output)
        print(f"Saved {plan['job_count']} unreviewed model responses to {args.output}; status={status}")


if __name__ == "__main__":
    main()
