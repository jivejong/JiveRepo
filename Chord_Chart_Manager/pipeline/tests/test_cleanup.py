"""The pre-ingestion cleanup step (R-134). All text is invented."""

from __future__ import annotations

import html
import json
import zipfile
from pathlib import Path

import batch_parse
import cleanup
from test_pipeline import _DEFAULT_TAB_SETTINGS, _HEADING_STYLES, _heading, _paragraph, _word_tab_paragraph


def _split(*parts: str) -> str:
    """One paragraph whose text is cut into one run per part, as Word often does."""
    runs = "".join(f'<w:r><w:rPr><w:sz w:val="20"/></w:rPr><w:t xml:space="preserve">{html.escape(part, quote=False)}</w:t></w:r>'
                   for part in parts)
    return f"<w:p>{runs}</w:p>"


def _write(path: Path, *paragraphs: str) -> None:
    xml = ('<?xml version="1.0" encoding="UTF-8"?>'
           '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
           f"<w:body>{''.join(paragraphs)}<w:sectPr/></w:body></w:document>")
    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as docx:
        docx.writestr("word/document.xml", xml.encode("utf-8"))
        docx.writestr("word/settings.xml", _DEFAULT_TAB_SETTINGS)
        docx.writestr("word/styles.xml", _HEADING_STYLES)


def _clean(tmp_path: Path, *paragraphs: str) -> tuple[list[str], dict[str, int], Path]:
    source = tmp_path / "in.docx"
    target = tmp_path / "out.docx"
    _write(source, *paragraphs)
    counts = cleanup.clean_package(source, target)
    xml = needs_xml(target)
    texts = [cleanup._paragraph_text(xml, items)[0] for items in cleanup._paragraphs(xml)]
    return texts, counts, source


def needs_xml(path: Path) -> bytes:
    with zipfile.ZipFile(path) as package:
        return package.read("word/document.xml")


# R-134
def test_curly_apostrophes_and_the_acute_accent_become_straight_even_across_runs(tmp_path: Path) -> None:
    texts, counts, _ = _clean(tmp_path, _split("Don", "\u2019", "t know \u00b4cause \u2018this\u2019"))
    assert texts == ["Don't know 'cause 'this'"]
    assert counts["curly_apostrophes"] == 4


# R-134
def test_curly_braces_become_brackets_and_a_line_of_bracketed_chords_loses_them(tmp_path: Path) -> None:
    texts, counts, _ = _clean(tmp_path, _split("{G} {D}", " {C} x2"), _split("note {x2}"))
    assert texts == ["G D C x2", "note [x2]"]
    assert counts["braces_to_brackets"] == 8


# R-134
def test_brackets_that_mark_a_chord_inside_a_lyric_or_a_label_are_kept(tmp_path: Path) -> None:
    kept = ["[D]Invented words [E9]here", "[G]", "[Verse] G D", "[G] and a word", "[2 x]"]
    texts, counts, _ = _clean(tmp_path, *[_split(text) for text in kept])
    assert texts == kept
    assert counts["chord_only_brackets"] == 0


# R-134
def test_an_en_dash_becomes_a_hyphen_everywhere_but_a_song_heading(tmp_path: Path) -> None:
    texts, counts, _ = _clean(tmp_path, _heading("Dash Song \u2013 C", None, "Fine Artist"),
                              _paragraph("[Verse]"), _split("C \u2013 G \u2013 D"))
    assert texts[0] == "Dash Song \u2013 C\tFine Artist"
    assert texts[2] == "C - G - D"
    assert counts["en_dash_outside_headings"] == 2


# R-134
def test_an_ellipsis_becomes_three_spaced_periods(tmp_path: Path) -> None:
    texts, counts, _ = _clean(tmp_path, _split("|C   |\u2026   G   |\u2026 |"))
    assert texts == ["|C   |. . .   G   |. . . |"]
    assert counts["ellipsis"] == 2


# R-134
def test_cleaning_changes_only_those_characters_and_a_second_pass_changes_nothing(tmp_path: Path) -> None:
    source = tmp_path / "in.docx"
    target = tmp_path / "out.docx"
    again = tmp_path / "again.docx"
    paragraph = ('<w:p><w:pPr><w:tabs><w:tab w:val="left" w:pos="720"/></w:tabs></w:pPr>'
                 '<w:r><w:t>Tom &amp; Jerry\u2019s</w:t></w:r><w:r><w:tab/></w:r><w:r><w:t>{x2}</w:t></w:r></w:p>')
    _write(source, paragraph)
    before = source.read_bytes()

    counts = cleanup.clean_package(source, target)

    assert source.read_bytes() == before
    expected = needs_xml(source).decode("utf-8").replace("\u2019", "'")
    assert needs_xml(target).decode("utf-8") == expected.replace("{x2}", "[x2]")
    assert counts["curly_apostrophes"] == 1 and counts["braces_to_brackets"] == 2
    assert sum(cleanup.clean_package(target, again).values()) == 0
    assert needs_xml(again) == needs_xml(target)


# R-134
def test_a_tab_stop_definition_is_not_mistaken_for_a_tab_in_the_text(tmp_path: Path) -> None:
    paragraph = ('<w:p><w:pPr><w:tabs><w:tab w:val="left" w:pos="720"/><w:tab w:val="left" w:pos="1440"/></w:tabs></w:pPr>'
                 '<w:r><w:t>{G}</w:t></w:r><w:r><w:t xml:space="preserve"> {D}</w:t></w:r></w:p>')
    texts, _, _ = _clean(tmp_path, paragraph)
    assert texts == ["G D"]


# R-134 R-131
def test_cleaning_lets_a_song_that_a_curly_apostrophe_used_to_block_load(tmp_path: Path) -> None:
    docs, out = tmp_path / "docs", tmp_path / "out"
    docs.mkdir()
    song = [_heading("Curly Song \u2013 C", None, "Fine Artist"), _paragraph("[Verse]"),
            _word_tab_paragraph("C", None, "G   ", None, "D"),
            _word_tab_paragraph("\tIt\u2019s an invented line")]
    _write(docs / "alpha.docx", *song)
    original = (docs / "alpha.docx").read_bytes()

    code = batch_parse.run(str(docs), str(out), per_doc=False, strict=False)

    report = json.loads((out / "report.json").read_text(encoding="utf-8"))
    songs = json.loads((out / "songs.json").read_text(encoding="utf-8"))
    assert code == 0 and (docs / "alpha.docx").read_bytes() == original
    assert report["cleanup"]["alpha.docx"]["curly_apostrophes"] == 1
    assert report["held_back_songs"] == []
    assert [s["title"] for s in songs] == ["Curly Song"]
    assert not (docs / "NeedsFixes.docx").exists()


def _song(title: str) -> list[str]:
    return [_heading(f"{title} \u2013 C", None, "Fine Artist"), _paragraph("[Verse]"),
            _paragraph("C   G"), _paragraph(f"Invented lyric for {title}")]


# R-134 R-089
def test_the_title_page_is_skipped_for_parsing_but_still_names_the_genre(tmp_path: Path) -> None:
    docs, out = tmp_path / "docs", tmp_path / "out"
    docs.mkdir()
    # A title page whose second line looks like a chord row would stop the parse if it were read.
    title_page = [_paragraph("Invented Genre Name"), _paragraph("C   G   D"), _paragraph("Compiled by nobody"),
                  "<w:p/>", "<w:p/>"]
    _write(docs / "alpha.docx", *title_page, *_song("Title Page Song"))
    original = (docs / "alpha.docx").read_bytes()

    code = batch_parse.run(str(docs), str(out), per_doc=False, strict=False)

    report = json.loads((out / "report.json").read_text(encoding="utf-8"))
    songs = json.loads((out / "songs.json").read_text(encoding="utf-8"))
    cleaned = needs_xml(out / "cleaned" / "alpha.docx")
    assert code == 0 and (docs / "alpha.docx").read_bytes() == original
    assert report["cleanup"]["alpha.docx"]["title_page_paragraphs"] == 5   # blank ones count
    assert report["cleanup"]["alpha.docx"]["title_page_text_lines"] == 3
    assert b"Compiled by nobody" not in cleaned and b"Title Page Song" in cleaned
    assert [s["title"] for s in songs] == ["Title Page Song"]
    assert (songs[0]["primary_genre"], songs[0]["primary_genre_source"]) == ("Invented Genre Name", "cover_page")


# R-134
def test_a_document_with_no_title_page_loses_nothing_and_a_second_pass_changes_nothing(tmp_path: Path) -> None:
    source, target, again = tmp_path / "in.docx", tmp_path / "out.docx", tmp_path / "again.docx"
    _write(source, *_song("First Song"), *_song("Second Song"))

    counts = cleanup.clean_package(source, target)

    assert counts["title_page_paragraphs"] == 0
    assert needs_xml(target) == needs_xml(source)
    assert cleanup.cover_line(source) is None

    _write(source, _paragraph("Invented Genre Name"), *_song("First Song"))
    first = cleanup.clean_package(source, target)
    assert first["title_page_paragraphs"] == 1
    assert sum(cleanup.clean_package(target, again).values()) == 0


NO_BREAK, EM_QUARTER, MEDIUM_MATH, ZERO_WIDTH = chr(0xA0), chr(0x2005), chr(0x205F), chr(0x200B)


# R-134
def test_a_no_break_space_and_other_unusual_spaces_become_a_plain_space(tmp_path: Path) -> None:
    texts, counts, _ = _clean(   # the heading comes first, or everything before it is a title page
        tmp_path, _heading(f"Space{NO_BREAK}Song \u2013 C", None, "Fine Artist"),
        _split(f"C{NO_BREAK}{NO_BREAK}G"), _split(f"Invented{EM_QUARTER}words{MEDIUM_MATH}here"),
        _split(f"a{ZERO_WIDTH}b plain  spaces"))
    assert texts[1:3] == ["C  G", "Invented words here"]
    assert texts[0] == "Space Song \u2013 C\tFine Artist"          # the heading keeps its en dash
    assert texts[3] == f"a{ZERO_WIDTH}b plain  spaces"             # only space characters change
    assert counts["unusual_spaces"] == 5


# R-134 R-131
def test_cleaning_lets_a_song_that_a_no_break_space_used_to_block_load(tmp_path: Path) -> None:
    docs, out = tmp_path / "docs", tmp_path / "out"
    docs.mkdir()
    song = [_heading("Space Song \u2013 C", None, "Fine Artist"), _paragraph("[Verse]"),
            _word_tab_paragraph("C", None, "G   ", None, "D"),
            _word_tab_paragraph(f"\tAn{NO_BREAK}invented{NO_BREAK}line")]
    _write(docs / "alpha.docx", *song)

    code = batch_parse.run(str(docs), str(out), per_doc=False, strict=False)

    report = json.loads((out / "report.json").read_text(encoding="utf-8"))
    songs = json.loads((out / "songs.json").read_text(encoding="utf-8"))
    assert code == 0 and report["held_back_songs"] == []
    assert report["cleanup"]["alpha.docx"]["unusual_spaces"] == 2
    assert [s["title"] for s in songs] == ["Space Song"]


# R-134
def test_a_title_page_of_more_than_two_text_lines_is_reported(tmp_path: Path) -> None:
    docs, out = tmp_path / "docs", tmp_path / "out"
    docs.mkdir()
    _write(docs / "alpha.docx", _paragraph("One"), _paragraph("Two"), _paragraph("Three"), *_song("Late Song"))

    code = batch_parse.run(str(docs), str(out), per_doc=False, strict=False)

    report = json.loads((out / "report.json").read_text(encoding="utf-8"))
    text = (out / "needs-fixes-report.txt").read_text(encoding="utf-8")
    assert code == 0 and report["cleanup"]["alpha.docx"]["title_page_text_lines"] == 3
    assert "Title pages with more than 2 lines of text" in text and "alpha.docx: 3 lines" in text


# R-134
def test_a_hyphen_between_a_heading_title_and_its_key_becomes_an_en_dash(tmp_path: Path) -> None:
    en = chr(0x2013)
    texts, counts, _ = _clean(
        tmp_path,
        _heading("Hyphen Song - G (B)", None, "Fine Artist"),
        _heading("Spaced Song -  Dm", None, "Fine Artist"),
        _heading("Heatwave - Martha And The Vandellas"),          # an artist, not a key
        _heading("Hey - A Love Story", None, "Fine Artist"),       # "A" is the start of a name
        _heading("Chi-lites Song " + en + " C", None, "Fine Artist"),   # already right; a hyphen inside a word
        _heading("Tab Song", None, "- G", None, "Fine Artist"),    # after a tab the title would keep the tab
        _paragraph("C - G - D"))                                  # the body is not a heading
    assert texts == [
        "Hyphen Song " + en + " G (B)\tFine Artist", "Spaced Song " + en + "  Dm\tFine Artist",
        "Heatwave - Martha And The Vandellas", "Hey - A Love Story\tFine Artist",
        "Chi-lites Song " + en + " C\tFine Artist", "Tab Song\t- G\tFine Artist", "C - G - D"]
    assert counts["heading_dash"] == 2


# R-134 R-131
def test_cleaning_gives_a_hyphen_heading_its_key(tmp_path: Path) -> None:
    docs, out = tmp_path / "docs", tmp_path / "out"
    docs.mkdir()
    _write(docs / "alpha.docx", _heading("Hyphen Song - D (E)", None, "Fine Artist"), _paragraph("[Verse]"),
           _paragraph("D   A"), _paragraph("Invented lyric"))

    code = batch_parse.run(str(docs), str(out), per_doc=False, strict=False)

    report = json.loads((out / "report.json").read_text(encoding="utf-8"))
    [song] = json.loads((out / "songs.json").read_text(encoding="utf-8"))
    assert code == 0 and report["cleanup"]["alpha.docx"]["heading_dash"] == 1
    assert (song["title"], song["performance_key"], song["alt_key"], song["artist"]) == (
        "Hyphen Song", "D", "E", "Fine Artist")


# R-134
def test_the_braces_of_an_inline_chord_in_a_lyric_line_are_kept(tmp_path: Path) -> None:
    texts, counts, _ = _clean(tmp_path, _split("{G}Invented words {C}here {x2}"), _split("{G} {C}"),
                              _split("{Am}{G}"), _split("Plain {Verse} words"))
    assert texts == ["{G}Invented words {C}here [x2]", "G C", "[Am][G]", "Plain [Verse] words"]
    assert counts["braces_to_brackets"] == 12


# R-134 R-131
def test_a_song_written_with_inline_chord_braces_loads_with_its_chords(tmp_path: Path) -> None:
    docs, out = tmp_path / "docs", tmp_path / "out"
    docs.mkdir()
    song = [_heading("Brace Song \u2013 G", None, "Fine Artist"), _paragraph("{G}Invented words {C}here"),
            _paragraph("{G}More invented {D}words")]
    _write(docs / "alpha.docx", *song)

    code = batch_parse.run(str(docs), str(out), per_doc=False, strict=False)

    report = json.loads((out / "report.json").read_text(encoding="utf-8"))
    [loaded] = json.loads((out / "songs.json").read_text(encoding="utf-8"))
    lines = [line for section in loaded["chart_content"]["sections"] for line in section["lines"]]
    assert code == 0 and report["held_back_songs"] == []
    assert [len(line["chords"]) for line in lines if line["type"] == "lyric"] == [2, 2]
    assert report["cleanup"]["alpha.docx"]["braces_to_brackets"] == 0

