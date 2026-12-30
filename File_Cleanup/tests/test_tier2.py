import base64
import csv
import json

import httpx
import pymupdf
import pytest

from file_cleanup.__main__ import main

RECEIPT = "ACME HARDWARE RECEIPT"


def page_with_text(document, text):
    page = document.new_page(width=400, height=200)
    page.insert_text((20, 100), text, fontsize=18)
    return page


def receipt_png():
    with pymupdf.open() as document:
        return page_with_text(document, RECEIPT).get_pixmap(dpi=150).tobytes("png")


def make_png(path):
    path.write_bytes(receipt_png())


def make_scanned_pdf(path):
    picture = receipt_png()
    with pymupdf.open() as document:
        page = document.new_page(width=400, height=200)
        page.insert_image(page.rect, stream=picture)
        document.save(path)


def plan_row(tmp_path, *options):
    assert main([str(tmp_path / "in"), str(tmp_path / "out"), *options]) == 0
    plan = max((tmp_path / "out" / "_logs").glob("plan_*.csv"))
    with plan.open(newline="", encoding="utf-8-sig") as plan_file:
        (row,) = csv.DictReader(plan_file)
    return row


def sent(ollama):
    request = json.loads(ollama.requests[-1].content)
    return request["model"], request["messages"][1]["content"]


@pytest.mark.parametrize(
    ("name", "make"), [("receipt.png", make_png), ("scan.pdf", make_scanned_pdf)]
)
def test_r005_scan_is_sent_to_the_vision_model_or_ocr(tmp_path, ollama, name, make):
    (tmp_path / "in").mkdir()
    make(tmp_path / "in" / name)
    assert plan_row(tmp_path, "--vision-model", "eyes")["extraction_tier"] == "tier2_vision"
    model, (_, image) = sent(ollama)
    header, payload = image["image_url"]["url"].split(",")
    assert (model, header) == ("eyes", "data:image/png;base64")
    assert base64.b64decode(payload).startswith(b"\x89PNG")

    assert plan_row(tmp_path, "--tier2-mode", "ocr")["extraction_tier"] == "tier2_ocr"
    model, content = sent(ollama)
    assert model == "gemma4:12b"
    assert "HARDWARE" in content


def test_r005_min_chars_decides_when_a_pdf_counts_as_a_scan(tmp_path, ollama):
    (tmp_path / "in").mkdir()
    with pymupdf.open() as document:
        page_with_text(document, RECEIPT)
        document.save(tmp_path / "in" / "short.pdf")
    assert plan_row(tmp_path)["extraction_tier"] == "tier2_vision"
    assert plan_row(tmp_path, "--min-chars", "10")["extraction_tier"] == "tier1_text"
    assert RECEIPT in sent(ollama)[1]


@pytest.mark.parametrize(
    ("name", "options", "cause"),
    [
        ("broken.pdf", [], "cannot read image"),
        ("broken.png", ["--tier2-mode", "ocr"], "cannot read image"),
        ("broken.png", [], "image rejected"),
    ],
)
def test_r005_damaged_scan_goes_to_review(tmp_path, ollama, capsys, name, options, cause):
    (tmp_path / "in").mkdir()
    (tmp_path / "in" / name).write_text("damaged")
    ollama.handle = lambda transport, request: httpx.Response(400, text="Failed to load image")
    row = plan_row(tmp_path, *options)
    assert (row["target_folder"], row["reason"].startswith(cause)) == ("_Review", True)
    assert cause in capsys.readouterr().err
