import sqlite3
from contextlib import closing
from dataclasses import replace

import pymupdf
import pytest
from docx import Document

from file_cleanup.__main__ import main
from file_cleanup.extractor import needs_tier2
from file_cleanup.scanner import FileRecord

TEXT = "Federal income tax return 2025:   wages,\nwithholding and the refund due."
SNIPPET = "Federal income tax return 2025: wages, withholding and the refund due."


def write_pdf(path, text, **save_options):
    with pymupdf.open() as document:
        document.new_page().insert_text((72, 72), text)
        document.save(path, **save_options)


def write_docx(path, text):
    document = Document()
    document.add_table(rows=1, cols=1).cell(0, 0).text = text
    document.save(path)


def write_text(path, text):
    path.write_text(text, encoding="utf-8")


def extract(tmp_path, *options):
    assert main([str(tmp_path / "in"), str(tmp_path / "out"), *options]) == 0
    with closing(sqlite3.connect(tmp_path / "out" / "_logs" / "manifest.sqlite")) as manifest:
        (row,) = manifest.execute("SELECT extraction_tier, snippet FROM files")
    return row


@pytest.mark.parametrize(
    ("name", "write"),
    [
        ("scan_001.pdf", write_pdf),
        ("form.docx", write_docx),
        ("notes.txt", write_text),
        ("notes.MD", write_text),
        ("rows.csv", write_text),
    ],
)
def test_r004_born_digital_text_becomes_a_bounded_snippet(tmp_path, name, write):
    (tmp_path / "in").mkdir()
    write(tmp_path / "in" / name, TEXT)
    assert extract(tmp_path) == ("tier1_text", SNIPPET)
    # A new cap re-extracts the unchanged file.
    assert extract(tmp_path, "--snippet-chars", "12") == ("tier1_text", SNIPPET[:12])
    assert extract(tmp_path) == ("tier1_text", SNIPPET)


def test_r004_image_only_pdf_is_left_for_tier2(tmp_path):
    (tmp_path / "in").mkdir()
    write_pdf(tmp_path / "in" / "scan.pdf", "")
    tier, snippet = extract(tmp_path)
    record = FileRecord("scan.pdf", 1, ".pdf", "", extraction_tier=tier, snippet=snippet)
    assert (tier, snippet, needs_tier2(record)) == ("none", "", True)
    assert not needs_tier2(replace(record, extension=".txt"))


@pytest.mark.parametrize(
    ("name", "write"),
    [
        ("broken.pdf", write_text),
        ("broken.docx", write_text),
        (
            "locked.pdf",
            lambda path, text: write_pdf(
                path, text, encryption=pymupdf.PDF_ENCRYPT_AES_256, user_pw="secret"
            ),
        ),
    ],
)
def test_r004_unreadable_file_warns_and_stays_in_the_plan(tmp_path, capsys, name, write):
    (tmp_path / "in").mkdir()
    write(tmp_path / "in" / name, TEXT)
    assert extract(tmp_path) == ("none", "")
    assert f"warning: no text from {tmp_path.resolve() / 'in' / name}" in capsys.readouterr().err
