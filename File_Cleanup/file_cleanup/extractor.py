import sys
from dataclasses import replace
from pathlib import Path

import pymupdf
from docx import Document
from docx.table import Table

from file_cleanup.scanner import FileRecord

MIN_CHARS = 50
TEXT_EXTENSIONS = frozenset({".txt", ".md", ".csv"})
SCANNABLE_EXTENSIONS = frozenset({".pdf", ".png", ".jpg", ".jpeg", ".webp"})
# Enough for any sensible snippet without loading a huge log or CSV whole.
TEXT_READ_LIMIT = 1_000_000


def add_snippets(records: tuple[FileRecord, ...], max_chars: int) -> tuple[FileRecord, ...]:
    return tuple(add_snippet(record, max_chars) for record in records)


def add_snippet(record: FileRecord, max_chars: int) -> FileRecord:
    if record.snippet_chars == max_chars:
        return record
    try:
        snippet, tier = extract_tier1(Path(record.src_path), max_chars)
    # The parsers raise many unrelated types on damaged files; none may stop the run.
    except Exception as error:
        print(f"warning: no text from {record.src_path}: {error}", file=sys.stderr)
        return record
    return replace(record, snippet=snippet, extraction_tier=tier, snippet_chars=max_chars)


def extract_tier1(path: Path, max_chars: int) -> tuple[str, str]:
    text = read_text(path)
    tier = "tier1_text" if len("".join(text.split())) >= MIN_CHARS else "none"
    return normalize_snippet(text, max_chars), tier


def read_text(path: Path) -> str:
    extension = path.suffix.lower()
    if extension in TEXT_EXTENSIONS:
        with path.open(encoding="utf-8-sig", errors="replace") as file:
            return file.read(TEXT_READ_LIMIT)
    if extension == ".pdf":
        return read_pdf_text(path)
    if extension == ".docx":
        return read_docx_text(path)
    return ""


def read_pdf_text(path: Path) -> str:
    with pymupdf.open(path) as document:
        return "\n".join(page.get_text() for page in document)


def read_docx_text(path: Path) -> str:
    parts = []
    for block in Document(str(path)).iter_inner_content():
        if isinstance(block, Table):
            parts += [cell.text for row in block.rows for cell in row.cells]
        else:
            parts.append(block.text)
    return "\n".join(parts)


def normalize_snippet(raw_text: str, max_chars: int) -> str:
    return " ".join(raw_text.split())[:max_chars]


def needs_tier2(record: FileRecord) -> bool:
    return record.extension in SCANNABLE_EXTENSIONS and record.extraction_tier == "none"
