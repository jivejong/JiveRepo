import csv
import json

import pymupdf
import pytest
from docx import Document

from file_cleanup.__main__ import main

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
def test_r004_born_digital_text_becomes_a_bounded_snippet(tmp_path, ollama, name, write):
    (tmp_path / "in").mkdir()
    write(tmp_path / "in" / name, TEXT)
    assert main([str(tmp_path / "in"), str(tmp_path / "out")]) == 0
    (plan,) = (tmp_path / "out" / "_logs").glob("plan_*.csv")
    with plan.open(newline="", encoding="utf-8-sig") as plan_file:
        (row,) = csv.DictReader(plan_file)
    assert row["extraction_tier"] == "tier1_text"
    (request,) = ollama.requests
    assert json.loads(request.content)["messages"][1]["content"].endswith(f"Content: {SNIPPET}")


def test_r004_snippet_is_cut_at_snippet_chars(tmp_path, ollama):
    (tmp_path / "in").mkdir()
    write_text(tmp_path / "in" / "notes.txt", TEXT)
    assert main([str(tmp_path / "in"), str(tmp_path / "out"), "--snippet-chars", "12"]) == 0
    (request,) = ollama.requests
    content = json.loads(request.content)["messages"][1]["content"]
    assert content.endswith(f"Content: {SNIPPET[:12]}")
