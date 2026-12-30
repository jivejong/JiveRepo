import hashlib
import json
import sys
from pathlib import Path

import httpx
from pydantic import ValidationError

from file_cleanup.cache import load_decision, save_decision
from file_cleanup.config import RunConfig
from file_cleanup.extractor import needs_tier2
from file_cleanup.scanner import FileRecord
from file_cleanup.validator import FileDecision, review_decision, validate_decision

# The first request also loads the model, which took about two minutes in SP-001.
REQUEST_TIMEOUT_SECONDS = 300
INSTRUCTION = (
    "Decide what to do with one file. action: 'move' files it into target_folder,"
    " 'keep' leaves it where it is, 'quarantine' marks it as junk."
    " target_folder must be exactly one of the folders listed below."
    " confidence is how sure you are, from 0 to 1. reason is one short line."
)


def classify_records(
    manifest: Path, records: tuple[FileRecord, ...], config: RunConfig, client: httpx.Client
) -> dict[str, FileDecision]:
    decisions = {}
    for record in records:
        # Images and scans wait for Tier 2; a guess from the name alone would be cached.
        if not needs_tier2(record):
            decisions[record.src_path] = classify_cached(manifest, record, config, client)
    return decisions


def classify_cached(
    manifest: Path, record: FileRecord, config: RunConfig, client: httpx.Client
) -> FileDecision:
    request = build_request(record, config.folders, config.text_model)
    request_hash = hashlib.sha256(json.dumps(request).encode()).hexdigest()
    decision = load_decision(manifest, record.src_path, request_hash)
    if decision is None:
        try:
            decision = classify_text(request, config.ollama_url, client)
        except ValidationError as error:
            cause = "; ".join(problem["msg"] for problem in error.errors())
            print(f"warning: bad model reply for {record.src_path}: {cause}", file=sys.stderr)
            return review_decision(0.0, f"bad model reply: {cause}")
        # Saved per file so a run that fails later keeps the finished work.
        save_decision(manifest, record.src_path, request_hash, decision)
    return validate_decision(decision, config.folders, config.confidence_threshold)


def build_request(record: FileRecord, folders: tuple[str, ...], model: str) -> dict:
    details = (
        f"Filename: {Path(record.src_path).name}\n"
        f"Extension: {record.extension}\n"
        f"Size in bytes: {record.size_bytes}\n"
        f"Modified: {record.modified_at}\n"
        f"Content: {record.snippet}"
    )
    return {
        "model": model,
        "messages": [
            {"role": "system", "content": f"{INSTRUCTION}\nFolders: {', '.join(folders)}"},
            {"role": "user", "content": details},
        ],
        "temperature": 0,
        "response_format": {
            "type": "json_schema",
            "json_schema": {"name": "FileDecision", "schema": FileDecision.model_json_schema()},
        },
    }


def classify_text(request: dict, ollama_url: str, client: httpx.Client) -> FileDecision:
    response = client.post(f"{ollama_url.rstrip('/')}/chat/completions", json=request)
    response.raise_for_status()
    return FileDecision.model_validate_json(response.json()["choices"][0]["message"]["content"])
