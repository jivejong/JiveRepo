"""
cleanup.py - the pre-ingestion cleanup step (R-134).

Each document is cleaned into a working copy before it is parsed. The original is
never changed. Every rule is one small function over the text of one paragraph; add
a rule to RULES when a new edge case turns up. A rule only ever replaces or deletes
single characters, so runs, fonts, sizes and tabs stay exactly as Word wrote them.

Standard library only; the chord check comes from chart_parser.
"""

from __future__ import annotations

import re
import unicodedata
import zipfile
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Optional
from xml.parsers import expat

import chart_parser as cp
import needs_fixes as nf

_W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
_ENTITY = re.compile(r"&(amp|lt|gt|quot|apos|#\d+|#x[0-9a-fA-F]+);")
_NAMED = {"amp": "&", "lt": "<", "gt": ">", "quot": '"', "apos": "'"}


@dataclass(frozen=True)
class Edit:
    start: int      # index of the first character replaced
    end: int        # one past the last character replaced
    text: str       # what replaces it ("" deletes)


@dataclass
class Rule:
    name: str
    description: str
    apply: Callable[[str, bool], list[Edit]]   # (paragraph text, is_heading) -> edits


# --- rules -----------------------------------------------------------------------

def _replace_chars(mapping: dict[str, str], skip_headings: bool = False):
    def rule(text: str, is_heading: bool) -> list[Edit]:
        if skip_headings and is_heading:
            return []
        return [Edit(i, i + 1, mapping[c]) for i, c in enumerate(text) if c in mapping]
    return rule


def _unusual_spaces(text: str, is_heading: bool) -> list[Edit]:
    """Any space character other than a plain space (a no-break space, an em or
    en space, a medium mathematical space and so on) becomes a plain space.

    Word uses them to hold a gap open, and the parser reads them as characters
    that are not ASCII, so a tab-aligned or paired lyric line holding one is not
    understood. A plain space is what the parser measures columns with.
    """
    return [Edit(i, i + 1, " ") for i, c in enumerate(text)
            if c != " " and unicodedata.category(c) == "Zs"]


_BRACE_CHORD = re.compile(r"\{([^{}\s]+)\}")
_TWO_LETTERS = re.compile(r"[A-Za-z]{2}")


def _braces_to_brackets(text: str, is_heading: bool) -> list[Edit]:
    """Curly braces become square brackets, except the braces of an inline chord.

    {G}word is the parser's inline chord notation, so in a line that has words of
    its own a brace holding a chord is kept. A line with no words is a row of
    chords, which the bracket rules below tidy, so its braces still change.
    """
    keep: set[int] = set()
    if not is_heading and _TWO_LETTERS.search(_BRACE_CHORD.sub("", text)):
        for match in _BRACE_CHORD.finditer(text):
            if cp.is_chord_token(match.group(1)):
                keep.update((match.start(), match.end() - 1))
    return [Edit(i, i + 1, "[" if c == "{" else "]")
            for i, c in enumerate(text) if c in "{}" and i not in keep]


_HEADING_SEPARATOR = re.compile(r" ([-" + chr(0x2014) + r"])\s")
_HEADING_KEY_FIELD = re.compile(
    r"[A-G][#b]?(?:m|min|maj|sus|dim|aug|add)?\d*(?:\s*\([A-G][#b]?m?\))?")


def _heading_dash(text: str, is_heading: bool) -> list[Edit]:
    """A song heading wants an en dash between the title and the key.

    A hyphen (or em dash) with a space on each side, followed by a field that is
    only a key, such as "G" or "G (B)", is that separator typed with the wrong
    dash, and the parser drops the key after it. A hyphen inside a word, and one
    followed by anything else ("Heatwave - Martha And The Vandellas"), are not. One
    that follows a tab is left for the owner: the parser would keep the tab in the title.
    """
    if not is_heading or EN_DASH in text:
        return []
    for match in _HEADING_SEPARATOR.finditer(text):
        field = text[match.end():].split("\t")[0].strip()
        if _HEADING_KEY_FIELD.fullmatch(field):
            return [Edit(match.start(1), match.end(1), EN_DASH)]
    return []


_BRACKETED = re.compile(r"\[([^\[\]\s]+)\]")
_REPEAT_OR_BAR = re.compile(r"\(?[xX]\d+\)?|\d+[xX]|\|+|-+|/")


def _chord_only_brackets(text: str, is_heading: bool) -> list[Edit]:
    """Remove the brackets from a line made only of bracketed chords.

    A chord in brackets inside a lyric line marks where the chord sits, so a
    paragraph with any other word is left alone, and so is a lone [X], which may be
    a section label.
    """
    if is_heading:
        return []
    tokens = [(m.group(0), m.start()) for m in re.finditer(r"[^\s]+", text)]
    if len(tokens) < 2:
        return []
    edits: list[Edit] = []
    for token, start in tokens:
        bracketed = _BRACKETED.fullmatch(token)
        if bracketed and cp.is_chord_token(bracketed.group(1)):
            edits.append(Edit(start, start + 1, ""))
            edits.append(Edit(start + len(token) - 1, start + len(token), ""))
        elif not (cp.is_chord_token(token) or _REPEAT_OR_BAR.fullmatch(token)):
            return []
    return edits


# Named so the source shows which character each rule means.
LEFT_QUOTE = chr(0x2018)    # curly single quote, opening
RIGHT_QUOTE = chr(0x2019)   # curly apostrophe
ACUTE = chr(0xB4)           # acute accent, sometimes typed as an apostrophe
EN_DASH = chr(0x2013)
ELLIPSIS = chr(0x2026)

RULES: list[Rule] = [
    Rule("braces_to_brackets", "Curly braces become square brackets, except the braces of an inline chord such as {G}word",
         _braces_to_brackets),
    Rule("curly_apostrophes", "Curly apostrophes (and the acute accent used as one) become a straight apostrophe",
         _replace_chars({LEFT_QUOTE: "'", RIGHT_QUOTE: "'", ACUTE: "'"})),
    Rule("chord_only_brackets", "A line made only of bracketed chords loses the brackets",
         _chord_only_brackets),
    Rule("en_dash_outside_headings", "An en dash becomes a hyphen everywhere except a song heading, which needs it",
         _replace_chars({EN_DASH: "-"}, skip_headings=True)),
    Rule("ellipsis", "An ellipsis character becomes three spaced periods",
         _replace_chars({ELLIPSIS: ". . ."})),
    Rule("unusual_spaces", "A no-break space or any other space character becomes a plain space",
         _unusual_spaces),
    Rule("heading_dash", "A hyphen between a song heading's title and its key becomes an en dash",
         _heading_dash),
]


# --- reading and rewriting document.xml ---------------------------------------------

@dataclass
class _Piece:
    start: int      # byte offset of the text inside its w:t element
    end: int


def _unescape(raw: str) -> str:
    def one(match: re.Match) -> str:
        body = match.group(1)
        if body in _NAMED:
            return _NAMED[body]
        return chr(int(body[2:], 16)) if body[1] == "x" else chr(int(body[1:]))
    return _ENTITY.sub(one, raw)


def _escape(text: str) -> str:
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


_TOKEN = re.compile(
    rb"<w:p(?:\s[^>]*?)?(/?)>"                  # a paragraph starts (self-closing: no content)
    rb"|</w:p>"                                   # a paragraph ends
    rb"|<w:t(?:\s[^>]*)?>[^<]*</w:t>"           # a run of text
    rb"|<w:tab\s*/>|<w:(?:br|cr)\b[^>]*/?>")   # a tab or a line break (not a tab stop definition)


def _paragraph_count(xml: bytes) -> int:
    """How many w:p the document holds, counted by a real XML parser."""
    count = [0]

    def start(name: str, attrs) -> None:
        if name == _W + " p":
            count[0] += 1

    parser = expat.ParserCreate(namespace_separator=" ")
    parser.StartElementHandler = start
    parser.Parse(xml, True)
    return count[0]


def _paragraphs(xml: bytes) -> list[list[Optional[_Piece]]]:
    """For each paragraph, in the parser's order, its items: a text piece, or None
    for a tab or line break. Text inside a nested paragraph belongs to that one.

    The tag pattern is exact for Word output (w: prefix, no CDATA). If it does not
    find as many paragraphs as the XML parser does, nothing is cleaned.
    """
    result: list[list[Optional[_Piece]]] = []
    stack: list[int] = []
    for match in _TOKEN.finditer(xml):
        token = match.group(0)
        if token == b"</w:p>":
            if stack:
                stack.pop()
        elif token.startswith(b"<w:p"):
            result.append([])
            if match.group(1) != b"/":
                stack.append(len(result) - 1)
        elif token.startswith(b"<w:t") and not token.startswith((b"<w:tab", b"<w:t/")):
            if stack:
                begin = match.start() + token.index(b">") + 1
                result[stack[-1]].append(_Piece(begin, match.end() - len(b"</w:t>")))
        elif stack:
            result[stack[-1]].append(None)
    if len(result) != _paragraph_count(xml):
        return []
    return result


def _paragraph_text(xml: bytes, items: list[Optional[_Piece]]) -> tuple[str, list[Optional[tuple[int, int]]]]:
    """The paragraph's text, and for each character the (item, offset) that holds it."""
    text: list[str] = []
    where: list[Optional[tuple[int, int]]] = []
    for index, item in enumerate(items):
        if item is None:
            text.append("\t")
            where.append(None)
            continue
        piece = _unescape(xml[item.start:item.end].decode("utf-8"))
        for offset, char in enumerate(piece):
            text.append(char)
            where.append((index, offset))
    return "".join(text), where


def _apply_rule(xml: bytes, rule: Rule, headings: set[int]) -> tuple[bytes, int]:
    paragraphs = _paragraphs(xml)
    changes: list[tuple[int, int, bytes]] = []   # (byte start, byte end, new bytes)
    count = 0
    for number, items in enumerate(paragraphs, 1):
        if not any(item is not None for item in items):
            continue
        text, where = _paragraph_text(xml, items)
        edits = rule.apply(text, number in headings)
        if not edits:
            continue
        count += len(edits)
        per_item: dict[int, list[Edit]] = {}
        for edit in edits:
            holder = where[edit.start]
            if holder is None:
                continue
            per_item.setdefault(holder[0], []).append(Edit(holder[1], holder[1] + (edit.end - edit.start), edit.text))
        for index, local in per_item.items():
            piece = items[index]
            original = _unescape(xml[piece.start:piece.end].decode("utf-8"))
            for edit in sorted(local, key=lambda e: e.start, reverse=True):
                original = original[:edit.start] + edit.text + original[edit.end:]
            changes.append((piece.start, piece.end, _escape(original).encode("utf-8")))
    for start, end, new in sorted(changes, reverse=True):
        xml = xml[:start] + new + xml[end:]
    return xml, count


def clean_document_xml(xml: bytes, headings: set[int]) -> tuple[bytes, dict[str, int]]:
    """Apply every rule in order. Returns the new XML and how many edits each rule made."""
    counts: dict[str, int] = {}
    for rule in RULES:
        xml, counts[rule.name] = _apply_rule(xml, rule, headings)
    return xml, counts


def heading_paragraphs(docx_path: Path) -> set[int]:
    """Paragraph numbers the parser treats as song headings (R-134 keeps their en dash)."""
    return {p.source_index for p in cp.load_paragraphs(str(docx_path))
            if cp._is_song_boundary_candidate(p)}


_TEXT_RUN = re.compile(rb"<w:t(?:\s[^>]*)?>([^<]*)</w:t>")


def skip_title_page(xml: bytes, first_heading: Optional[int]) -> tuple[bytes, int, int]:
    """Drop everything before the first song heading: the title page.

    Whole top-level elements are removed. Returns the new XML, how many
    paragraphs went (blank ones count) and how many of those hold text. A
    document with no heading, or none before it, is unchanged.
    """
    if first_heading is None:
        return xml, 0, 0
    body = nf.scan_body(xml)
    doomed = [child for child in body.children
              if child.first is not None and child.last < first_heading]
    removed = sum(child.last - child.first + 1 for child in doomed)
    with_text = sum(1 for child in doomed
                    if any(run.strip() for run in _TEXT_RUN.findall(xml[child.start:child.end])))
    for child in reversed(doomed):
        xml = xml[:child.start] + xml[child.end:]
    return xml, removed, with_text


def cover_line(docx_path: Path) -> Optional[str]:
    """The Genre a title page names: its first plain line, as the parser reads it.

    The title page is skipped for parsing, but this line is still the document's
    Genre (R-089), so the parser is asked for it on the title page alone.
    """
    paragraphs = cp.load_paragraphs(str(docx_path))
    first = next((i for i, p in enumerate(paragraphs) if cp._is_song_boundary_candidate(p)), None)
    if first is None or first == 0:
        return None
    title_page = [p for p in paragraphs[:first] if not cp._is_meaningful_preheading_chart(p)]
    songs = cp.parse_songs(title_page + [paragraphs[first]], source_document=None)
    return songs[0].primary_genre if songs else None


def clean_package(source: Path, target: Path) -> dict[str, int]:
    """Write a cleaned copy of a .docx; the original is left as it is."""
    paragraphs = cp.load_paragraphs(str(source))
    headings = {p.source_index for p in paragraphs if cp._is_song_boundary_candidate(p)}
    with zipfile.ZipFile(source) as original, zipfile.ZipFile(
            target, "w", compression=zipfile.ZIP_DEFLATED) as copy:
        counts: dict[str, int] = {}
        for item in original.infolist():
            data = original.read(item)
            if item.filename == "word/document.xml":
                data, counts = clean_document_xml(data, headings)
                # Last, because it renumbers the paragraphs the rules above used.
                data, counts["title_page_paragraphs"], counts["title_page_text_lines"] = skip_title_page(
                    data, min(headings) if headings else None)
            copy.writestr(item, data)
    return counts
