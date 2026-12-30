import hashlib
import sqlite3
from contextlib import closing
from dataclasses import astuple, replace
from pathlib import Path

from file_cleanup.scanner import FileRecord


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
            "INSERT OR REPLACE INTO files(src_path, size_bytes, extension, modified_at, sha256,"
            " extraction_tier, snippet, snippet_chars) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            [astuple(record) for record in records],
        )
