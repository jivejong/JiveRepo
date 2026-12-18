"""
needs_fixes.py - copy held-back songs verbatim into NeedsFixes.docx (R-131 to R-133).

A song the parser cannot read is held back from the load. Its Word paragraphs are
copied, byte for byte, from its source document into NeedsFixes.docx, where the
owner corrects them and the next run loads them like any other document.

Only the standard library is used: document.xml is cut and spliced as raw bytes, so
namespace declarations, fonts, sizes and tabs stay exactly as Word wrote them.
"""

from __future__ import annotations

import json
import os
import re
import zipfile
from dataclasses import dataclass
from pathlib import Path
from typing import Optional
from xml.parsers import expat

NEEDS_FIXES_NAME = "NeedsFixes.docx"
ORIGINS_NAME = "NeedsFixes.origins.json"
_W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
_LINKED_CONTENT = re.compile(
    rb"\sr:(?:id|embed|link|pict)=|<w:(?:footnote|endnote|comment)Reference\b")


# The first page of a new NeedsFixes.docx: a title page like the owner's other documents,
# which the cleanup step (R-134) drops before parsing. It sits in front of the first song
# so that the first song is never taken for the title page.
TITLE_PAGE = (
    b'<w:p><w:r><w:rPr><w:b/></w:rPr><w:t>Needs Fixes</w:t></w:r></w:p>'
    b'<w:p><w:r><w:t>Songs the import could not read. Fix them here and run the import again.</w:t></w:r>'
    b'<w:r><w:br w:type="page"/></w:r></w:p>'
)


class NeedsFixesError(RuntimeError):
    """The fix document could not be written safely; nothing was changed."""


@dataclass
class _Child:
    start: int
    end: int
    first: Optional[int]   # first and last paragraph number (1-based), if any
    last: Optional[int]
    local_name: str


@dataclass
class _Body:
    children: list[_Child]
    head_end: int          # offset where the first body child begins
    body_end: int          # offset of the closing body tag
    paragraphs: int        # how many w:p the document holds


def scan_body(document_xml: bytes) -> _Body:
    """Find every top-level child of w:body, with the paragraphs it holds.

    Paragraph numbers match the parser's source_index: document order over every
    w:p, nested ones included, starting at 1.
    """
    parser = expat.ParserCreate(namespace_separator=" ")
    state = {"depth": 0, "paragraph": 0, "body_end": None, "head_end": None}
    children: list[_Child] = []

    def start(name: str, attrs) -> None:
        depth = state["depth"]
        state["depth"] = depth + 1
        index = parser.CurrentByteIndex
        uri, _, local = name.rpartition(" ")
        if depth == 2:
            if state["head_end"] is None:
                state["head_end"] = index
            children.append(_Child(index, index, None, None, local))
        if uri == _W and local == "p":
            state["paragraph"] += 1
            if depth >= 2 and children:
                child = children[-1]
                if child.first is None:
                    child.first = state["paragraph"]
                child.last = state["paragraph"]

    def end(name: str) -> None:
        state["depth"] -= 1
        if state["depth"] == 1:
            state["body_end"] = parser.CurrentByteIndex

    parser.StartElementHandler = start
    parser.EndElementHandler = end
    parser.Parse(document_xml, True)
    body_end = state["body_end"]
    if body_end is None:
        raise NeedsFixesError("document.xml has no w:body")
    for position, child in enumerate(children):
        child.end = children[position + 1].start if position + 1 < len(children) else body_end
    head_end = state["head_end"] if state["head_end"] is not None else body_end
    return _Body(children, head_end, body_end, state["paragraph"])


def song_spans(boundaries: list[int], paragraph_count: int) -> list[tuple[int, int]]:
    """Paragraph range (first, last) of each song, from the parser's heading positions."""
    spans = []
    for position, first in enumerate(boundaries):
        last = boundaries[position + 1] - 1 if position + 1 < len(boundaries) else paragraph_count
        spans.append((first, last))
    return spans


def song_bytes(document_xml: bytes, body: _Body, span: tuple[int, int]) -> bytes:
    """The raw XML of the top-level elements that hold the paragraphs of one song."""
    first, last = span
    pieces = [document_xml[child.start:child.end] for child in body.children
              if child.first is not None and first <= child.first <= last]
    return b"".join(pieces)


def copy_problem(piece: bytes) -> Optional[str]:
    """Why a song cannot be copied by itself, or None when it can."""
    if not piece:
        return "no_paragraphs_found_for_song"
    if _LINKED_CONTENT.search(piece):
        return "song_has_linked_content_such_as_images_links_notes_or_comments"
    return None


def read_document(path: Path) -> bytes:
    with zipfile.ZipFile(path) as package:
        return package.read("word/document.xml")


def _rewrite_package(source: Path, target: Path, document_xml: bytes) -> None:
    """Write a copy of the package at source with a new word/document.xml."""
    with zipfile.ZipFile(source) as original, zipfile.ZipFile(
            target, "w", compression=zipfile.ZIP_DEFLATED) as copy:
        for item in original.infolist():
            data = document_xml if item.filename == "word/document.xml" else original.read(item)
            copy.writestr(item, data)


def stage_append(needs_path: Path, template_path: Path, pieces: list[bytes]) -> Path:
    """Build the new NeedsFixes.docx beside the old one and return its path.

    The pieces are added at the end of the body, before its final section
    properties. When NeedsFixes.docx does not exist yet it is made from
    template_path's package, so it carries that document's styles and settings, and
    it starts with a two-line title page (TITLE_PAGE).
    Nothing is replaced until commit_append.
    """
    temp = needs_path.with_name(needs_path.name + ".tmp")
    if needs_path.exists():
        xml = read_document(needs_path)
        body = scan_body(xml)
        last = body.children[-1] if body.children else None
        insert_at = last.start if last is not None and last.local_name == "sectPr" else body.body_end
        new_xml = xml[:insert_at] + b"".join(pieces) + xml[insert_at:]
        _rewrite_package(needs_path, temp, new_xml)
    else:
        xml = read_document(template_path)
        body = scan_body(xml)
        tail = b"".join(xml[child.start:child.end] for child in body.children
                        if child.local_name == "sectPr")
        new_xml = xml[:body.head_end] + TITLE_PAGE + b"".join(pieces) + tail + xml[body.body_end:]
        _rewrite_package(template_path, temp, new_xml)
    return temp


def commit_append(temp: Path, needs_path: Path) -> None:
    os.replace(temp, needs_path)


def discard_append(temp: Path) -> None:
    if temp.exists():
        temp.unlink()


def read_origins(directory: Path) -> list[dict]:
    path = directory / ORIGINS_NAME
    if not path.exists():
        return []
    data = json.loads(path.read_text(encoding="utf-8"))
    return data.get("songs", [])


def write_origins(directory: Path, songs: list[dict]) -> None:
    path = directory / ORIGINS_NAME
    temp = path.with_name(path.name + ".tmp")
    temp.write_text(json.dumps({"version": 1, "songs": songs}, indent=2, ensure_ascii=False)
                    + "\n", encoding="utf-8")
    os.replace(temp, path)
