import base64
import hashlib
import json
import sys
from pathlib import Path

import httpx
from pydantic import ValidationError

from file_cleanup.cache import load_decision, save_decision
from file_cleanup.config import RunConfig
from file_cleanup.extractor import inspect_tier2, needs_tier2
from file_cleanup.scanner import FileRecord
from file_cleanup.validator import FileDecision, review_decision, validate_decision

# The first request also loads the model, which took about two minutes in SP-001.
REQUEST_TIMEOUT_SECONDS = 300
# A rendered PDF page is a PNG.
IMAGE_TYPES = {
    ".pdf": "image/png",
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".webp": "image/webp",
}
INSTRUCTION = (
    "Decide what to do with one file. action: 'move' files it into target_folder,"
    " 'keep' leaves it where it is, 'quarantine' marks it as junk."
    " target_folder must be exactly one of the folders listed below."
    " confidence is how sure you are, from 0 to 1. reason is one short line."
)


def classify_records(
    manifest: Path, records: tuple[FileRecord, ...], config: RunConfig, client: httpx.Client
) -> tuple[tuple[FileRecord, ...], dict[str, FileDecision]]:
    inspected, decisions = [], {}
    for record in records:
        record, decision = classify_record(manifest, record, config, client)
        inspected.append(record)
        decisions[record.src_path] = decision
    return tuple(inspected), decisions


def classify_record(
    manifest: Path, record: FileRecord, config: RunConfig, client: httpx.Client
) -> tuple[FileRecord, FileDecision]:
    image = None
    if needs_tier2(record):
        try:
            record, image = inspect_tier2(record, config.tier2_mode, config.snippet_chars)
        # The PDF and OCR libraries raise many unrelated types on damaged files.
        except Exception as error:
            return record, review_failure(record.src_path, f"cannot read image: {error}")
    request = build_request(record, image, config)
    return record, classify_cached(manifest, record.src_path, request, config, client)


def classify_cached(
    manifest: Path, src_path: str, request: dict, config: RunConfig, client: httpx.Client
) -> FileDecision:
    request_hash = hashlib.sha256(json.dumps(request).encode()).hexdigest()
    decision = load_decision(manifest, src_path, request_hash)
    if decision is None:
        try:
            decision = request_decision(request, config.ollama_url, client)
        except ValidationError as error:
            cause = "; ".join(problem["msg"] for problem in error.errors())
            return review_failure(src_path, f"bad model reply: {cause}")
        except httpx.HTTPStatusError as error:
            # Ollama answers 400 for an image it cannot decode; anything else stops the run.
            has_image = isinstance(request["messages"][1]["content"], list)
            if not has_image or error.response.status_code != 400:
                raise
            return review_failure(src_path, f"image rejected: {error.response.text.strip()}")
        # Saved per file so a run that fails later keeps the finished work.
        save_decision(manifest, src_path, request_hash, decision)
    return validate_decision(decision, config.folders, config.confidence_threshold)


def review_failure(src_path: str, cause: str) -> FileDecision:
    print(f"warning: {src_path}: {cause}", file=sys.stderr)
    return review_decision(0.0, cause)


def build_request(record: FileRecord, image: bytes | None, config: RunConfig) -> dict:
    content = (
        f"Filename: {Path(record.src_path).name}\n"
        f"Extension: {record.extension}\n"
        f"Size in bytes: {record.size_bytes}\n"
        f"Modified: {record.modified_at}\n"
        f"Content: {record.snippet}"
    )
    model = config.text_model
    if image is not None:
        model = config.vision_model
        url = f"data:{IMAGE_TYPES[record.extension]};base64,{base64.b64encode(image).decode()}"
        content = [
            {"type": "text", "text": f"{content}\nThe image is the file, or its first page."},
            {"type": "image_url", "image_url": {"url": url}},
        ]
    return {
        "model": model,
        "messages": [
            {"role": "system", "content": f"{INSTRUCTION}\nFolders: {', '.join(config.folders)}"},
            {"role": "user", "content": content},
        ],
        "temperature": 0,
        "response_format": {
            "type": "json_schema",
            "json_schema": {"name": "FileDecision", "schema": FileDecision.model_json_schema()},
        },
    }


def request_decision(request: dict, ollama_url: str, client: httpx.Client) -> FileDecision:
    response = client.post(f"{ollama_url.rstrip('/')}/chat/completions", json=request)
    response.raise_for_status()
    return FileDecision.model_validate_json(response.json()["choices"][0]["message"]["content"])
