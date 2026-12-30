import hashlib
import json
import sqlite3
from contextlib import closing
from dataclasses import astuple, replace
from pathlib import Path

from file_cleanup.scanner import FileRecord
from file_cleanup.validator import FileDecision


def open_manifest(manifest: Path) -> sqlite3.Connection:
    manifest.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(manifest)
    connection.execute(
        "CREATE TABLE IF NOT EXISTS files(src_path TEXT PRIMARY KEY, size_bytes INTEGER,"
        " extension TEXT, modified_at TEXT, sha256 TEXT, extraction_tier TEXT, snippet TEXT,"
        " decision_json TEXT, snippet_chars INTEGER)"
    )
    return connection


def restore_cached(manifest: Path, records: tuple[FileRecord, ...]) -> tuple[FileRecord, ...]:
    with closing(open_manifest(manifest)) as connection:
        rows = connection.execute(
            "SELECT src_path, size_bytes, modified_at, sha256, extraction_tier, snippet,"
            " snippet_chars FROM files"
        )
        cached = {(path, size, modified): rest for path, size, modified, *rest in rows}
    restored = []
    for record in records:
        key = (record.src_path, record.size_bytes, record.modified_at)
        if key in cached:
            sha256, extraction_tier, snippet, snippet_chars = cached[key]
            record = replace(
                record,
                sha256=sha256,
                extraction_tier=extraction_tier,
                snippet=snippet,
                snippet_chars=snippet_chars,
            )
        restored.append(record)
    return tuple(restored)


def add_missing_hashes(
    records: tuple[FileRecord, ...], needing_hash: tuple[FileRecord, ...]
) -> tuple[FileRecord, ...]:
    paths = {record.src_path for record in needing_hash if record.sha256 is None}
    return tuple(
        replace(record, sha256=hash_file(Path(record.src_path)))
        if record.src_path in paths
        else record
        for record in records
    )


def hash_file(path: Path) -> str:
    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


def save_records(manifest: Path, records: tuple[FileRecord, ...]) -> None:
    with closing(open_manifest(manifest)) as connection, connection:
        connection.executemany(
            # An upsert, because REPLACE would erase the cached decision.
            "INSERT INTO files(src_path, size_bytes, extension, modified_at, sha256,"
            " extraction_tier, snippet, snippet_chars) VALUES (?, ?, ?, ?, ?, ?, ?, ?)"
            " ON CONFLICT(src_path) DO UPDATE SET size_bytes = excluded.size_bytes,"
            " extension = excluded.extension, modified_at = excluded.modified_at,"
            " sha256 = excluded.sha256, extraction_tier = excluded.extraction_tier,"
            " snippet = excluded.snippet, snippet_chars = excluded.snippet_chars",
            [astuple(record) for record in records],
        )


def load_decision(manifest: Path, src_path: str, request_hash: str) -> FileDecision | None:
    with closing(open_manifest(manifest)) as connection:
        row = connection.execute(
            "SELECT decision_json FROM files WHERE src_path = ?", (src_path,)
        ).fetchone()
    if row is None or row[0] is None:
        return None
    cached = json.loads(row[0])
    if cached["request_hash"] != request_hash:
        return None
    return FileDecision.model_validate(cached["decision"])


def save_decision(
    manifest: Path, src_path: str, request_hash: str, decision: FileDecision
) -> None:
    cached = {"request_hash": request_hash, "decision": decision.model_dump()}
    with closing(open_manifest(manifest)) as connection, connection:
        connection.execute(
            "UPDATE files SET decision_json = ? WHERE src_path = ?",
            (json.dumps(cached), src_path),
        )
