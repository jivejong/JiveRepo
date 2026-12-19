"""Held-back songs and NeedsFixes.docx (R-131, R-132, R-133). All text is invented."""

from __future__ import annotations

import json
import zipfile
from pathlib import Path

import batch_parse
import chart_parser
import load_songs as loader
import needs_fixes
from test_pipeline import (
    _DEFAULT_TAB_SETTINGS, _HEADING_STYLES, _heading, _paragraph, _word_tab_paragraph)


def _good(title: str, artist: str) -> list[str]:
    return [_heading(f"{title} – C", None, artist), _paragraph("[Verse]"),
            _paragraph("C   G"), _paragraph(f"Invented lyric for {title}")]


def _bad(title: str, artist: str) -> list[str]:
    """A song whose tab layout the parser cannot map (a font other than Courier New)."""
    return [_heading(f"{title} – C", None, artist), _paragraph("[Verse]"),
            _word_tab_paragraph("C", None, "G   ", None, "D").replace("Courier New", "Arial"),
            _word_tab_paragraph(f"invented lyric for {title}")]


def _write(path: Path, *songs: list[str]) -> None:
    body = "".join(paragraph for song in songs for paragraph in song)
    xml = ('<?xml version="1.0" encoding="UTF-8"?>'
           '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
           f"<w:body>{body}<w:sectPr/></w:body></w:document>")
    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as docx:
        docx.writestr("word/document.xml", xml.encode("utf-8"))
        docx.writestr("word/settings.xml", _DEFAULT_TAB_SETTINGS)
        docx.writestr("word/styles.xml", _HEADING_STYLES)


def _run(docs: Path, out: Path) -> tuple[int, dict, list[dict]]:
    code = batch_parse.run(str(docs), str(out), per_doc=False, strict=False)
    if code != 0:
        return code, {}, []
    report = json.loads((out / "report.json").read_text(encoding="utf-8"))
    songs = json.loads((out / "songs.json").read_text(encoding="utf-8"))
    return code, report, songs


def _owner_fixes_fonts(path: Path) -> None:
    """What the owner does in Word: give the tabbed lines the Courier New font."""
    with zipfile.ZipFile(path) as original:
        parts = {item.filename: original.read(item) for item in original.infolist()}
    parts["word/document.xml"] = parts["word/document.xml"].replace(b"Arial", b"Courier New")
    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as docx:
        for name, data in parts.items():
            docx.writestr(name, data)


def _document_xml(path: Path) -> bytes:
    return needs_fixes.read_document(path)


# R-131 R-089
def test_a_failing_song_is_held_back_and_the_others_load(tmp_path: Path) -> None:
    docs, out = tmp_path / "docs", tmp_path / "out"
    docs.mkdir()
    _write(docs / "alpha.docx", _good("Good One", "Fine Artist"), _bad("Bad One", "Other Artist"))

    code, report, songs = _run(docs, out)

    assert code == 0
    assert [s["title"] for s in songs] == ["Good One"]
    assert songs[0]["primary_genre"] == "alpha"
    assert songs[0]["primary_genre_source"] == "filename_fallback"
    assert loader._explicit_categories(songs[0]) == (["alpha"], [], "alpha")
    loader.validate_parser_diagnostics(songs)   # what is left passes the loader preflight
    [held] = report["held_back_songs"]
    assert held["title"] == "Bad One"
    assert any("word_tab_placement_unresolved" in problem for problem in held["problems"])
    text = (out / "needs-fixes-report.txt").read_text(encoding="utf-8")
    assert "Bad One" in text and "invented lyric" not in text
    assert "invented lyric" not in json.dumps(report)


# R-131 R-090
def test_the_loader_preflight_still_rejects_a_failing_song(tmp_path: Path) -> None:
    docs = tmp_path / "docs"
    docs.mkdir()
    _write(docs / "alpha.docx", _bad("Bad One", "Other Artist"))
    song = chart_parser.song_to_dict(chart_parser.parse_docx(str(docs / "alpha.docx"))[0])
    song["primary_genre_source"] = None

    try:
        loader.validate_parser_diagnostics([song])
    except loader.ParserValidationError as exc:
        assert any("word_tab_placement_unresolved" in problem for problem in exc.problems)
    else:
        raise AssertionError("the preflight must reject a song with a blocking warning")


# R-132
def test_a_held_back_song_is_copied_verbatim_and_a_rerun_changes_nothing(tmp_path: Path) -> None:
    docs, out = tmp_path / "docs", tmp_path / "out"
    docs.mkdir()
    alpha = docs / "alpha.docx"
    _write(alpha, _good("Good One", "Fine Artist"), _bad("Bad One", "Other Artist"))
    source_bytes = alpha.read_bytes()

    _run(docs, out)

    needs = docs / "NeedsFixes.docx"
    assert alpha.read_bytes() == source_bytes
    original_song = [s for s in chart_parser.parse_docx(str(alpha)) if s.title == "Bad One"][0]
    [copied] = chart_parser.parse_docx(str(needs))
    assert (copied.title, copied.artist) == ("Bad One", "Other Artist")
    assert copied.chart_content == original_song.chart_content
    assert copied.warnings and [w["code"] for w in copied.warnings] == \
        [w["code"] for w in original_song.warnings]
    for paragraph in _bad("Bad One", "Other Artist"):
        assert paragraph.encode("utf-8") in _document_xml(needs)   # byte for byte
    assert b"Fine Artist" not in _document_xml(needs)

    first = needs.read_bytes()
    code, report, songs = _run(docs, tmp_path / "out2")
    assert code == 0 and needs.read_bytes() == first
    assert [s["title"] for s in songs] == ["Good One"]
    assert [h["status"] for h in report["held_back_songs"]] == ["still failing in NeedsFixes.docx"]


# R-132 R-133
def test_a_fixed_song_loads_from_needs_fixes_and_not_from_its_document(tmp_path: Path) -> None:
    docs, out = tmp_path / "docs", tmp_path / "out"
    docs.mkdir()
    _write(docs / "alpha.docx", _good("Good One", "Fine Artist"), _bad("Bad One", "Other Artist"))
    _run(docs, out)
    _owner_fixes_fonts(docs / "NeedsFixes.docx")

    code, report, songs = _run(docs, tmp_path / "out2")

    assert code == 0
    assert sorted((s["title"], s["source_document"]) for s in songs) == [
        ("Bad One", "NeedsFixes.docx"), ("Good One", "alpha.docx")]
    assert report["held_back_songs"] == []
    assert [s["title"] for s in report["skipped_in_needs_fixes"]] == ["Bad One"]
    loader._validate_batch(songs)   # no cross-source collision: the song is in one document


# R-132
def test_failures_from_a_second_document_are_added_and_owner_edits_survive(tmp_path: Path) -> None:
    docs, out = tmp_path / "docs", tmp_path / "out"
    docs.mkdir()
    _write(docs / "alpha.docx", _good("Good One", "Fine Artist"), _bad("Bad One", "Other Artist"))
    _run(docs, out)
    _owner_fixes_fonts(docs / "NeedsFixes.docx")
    fixed_copy = _document_xml(docs / "NeedsFixes.docx")
    _write(docs / "beta.docx", _bad("Second Bad", "Third Artist"), _good("Fine Two", "Fourth Artist"))

    code, report, songs = _run(docs, tmp_path / "out2")

    assert code == 0
    titles = [s.title for s in chart_parser.parse_docx(str(docs / "NeedsFixes.docx"))]
    assert titles == ["Bad One", "Second Bad"]
    after = _document_xml(docs / "NeedsFixes.docx")
    kept = "".join(_bad("Bad One", "Other Artist")).replace("Arial", "Courier New").encode("utf-8")
    added = "".join(_bad("Second Bad", "Third Artist")).encode("utf-8")
    assert kept in fixed_copy and kept in after and added in after   # the owner's edit is untouched
    assert after.index(kept) < after.index(added)
    assert sorted(s["title"] for s in songs) == ["Bad One", "Fine Two", "Good One"]
    assert [h["title"] for h in report["held_back_songs"]] == ["Second Bad"]


# R-133
def test_retitling_a_song_in_needs_fixes_does_not_bring_the_original_back(tmp_path: Path) -> None:
    docs, out = tmp_path / "docs", tmp_path / "out"
    docs.mkdir()
    _write(docs / "alpha.docx", _good("Good One", "Fine Artist"), _bad("Bad One", "Other Artist"))
    _run(docs, out)
    needs = docs / "NeedsFixes.docx"
    _owner_fixes_fonts(needs)
    with zipfile.ZipFile(needs) as original:
        parts = {item.filename: original.read(item) for item in original.infolist()}
    parts["word/document.xml"] = parts["word/document.xml"].replace(b"Other Artist", b"Corrected Artist")
    with zipfile.ZipFile(needs, "w", compression=zipfile.ZIP_DEFLATED) as docx:
        for name, data in parts.items():
            docx.writestr(name, data)

    code, report, songs = _run(docs, tmp_path / "out2")

    assert code == 0
    assert [(s["title"], s["artist"]) for s in songs if s["title"] == "Bad One"] == [
        ("Bad One", "Corrected Artist")]
    assert [s.artist for s in chart_parser.parse_docx(str(needs))] == ["Corrected Artist"]
    assert report["held_back_songs"] == []


# R-133 R-089
def test_a_song_moved_to_needs_fixes_keeps_the_genre_of_its_document(tmp_path: Path) -> None:
    docs, out = tmp_path / "docs", tmp_path / "out"
    docs.mkdir()
    _write(docs / "alpha.docx", _bad("Bad One", "Other Artist"))
    _run(docs, out)
    _owner_fixes_fonts(docs / "NeedsFixes.docx")

    _, _, songs = _run(docs, tmp_path / "out2")

    [song] = songs
    assert (song["source_document"], song["primary_genre"], song["primary_genre_source"]) == (
        "NeedsFixes.docx", "alpha", "filename_fallback")


# R-133
def test_the_origins_record_says_why_a_song_was_held_back(tmp_path: Path) -> None:
    docs, out = tmp_path / "docs", tmp_path / "out"
    docs.mkdir()
    _write(docs / "alpha.docx", _bad("Bad One", "Other Artist"))

    _, report, _ = _run(docs, out)

    [held] = report["held_back_songs"]
    [record] = json.loads(
        (docs / "NeedsFixes.origins.json").read_text(encoding="utf-8"))["songs"]
    assert record["reasons"] == held["problems"]
    assert any("word_tab_placement_unresolved" in reason for reason in record["reasons"])


# R-132
def test_nothing_is_written_while_needs_fixes_is_open_in_word(tmp_path: Path) -> None:
    docs, out = tmp_path / "docs", tmp_path / "out"
    docs.mkdir()
    _write(docs / "alpha.docx", _good("Good One", "Fine Artist"), _bad("Bad One", "Other Artist"))
    (docs / "~$NeedsFixes.docx").write_bytes(b"lock")

    code, _, _ = _run(docs, out)

    assert code == 1
    assert not (docs / "NeedsFixes.docx").exists()
    assert not (docs / "NeedsFixes.origins.json").exists()


# R-132
def test_a_song_with_linked_content_is_reported_not_copied(tmp_path: Path) -> None:
    docs, out = tmp_path / "docs", tmp_path / "out"
    docs.mkdir()
    linked = _bad("Linked One", "Other Artist")
    linked[1] = linked[1].replace("<w:p>", '<w:p><w:hyperlink r:id="rId9"><w:r><w:t>x</w:t></w:r></w:hyperlink>', 1)
    _write(docs / "alpha.docx", _good("Good One", "Fine Artist"), linked)
    xml_fix = b'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
    with zipfile.ZipFile(docs / "alpha.docx") as original:
        parts = {item.filename: original.read(item) for item in original.infolist()}
    parts["word/document.xml"] = parts["word/document.xml"].replace(
        xml_fix, xml_fix + b' xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"', 1)
    with zipfile.ZipFile(docs / "alpha.docx", "w") as docx:
        for name, data in parts.items():
            docx.writestr(name, data)

    code, report, songs = _run(docs, out)

    assert code == 0 and not (docs / "NeedsFixes.docx").exists()
    assert [s["title"] for s in songs] == ["Good One"]
    assert report["held_back_songs"][0]["status"].startswith("not copied")


# R-122
def test_recording_where_songs_start_does_not_change_the_parser_output(tmp_path: Path) -> None:
    path = tmp_path / "alpha.docx"
    _write(path, _good("Good One", "Fine Artist"), _bad("Bad One", "Other Artist"), _good("Last One", "Last Artist"))
    boundaries: list[int] = []

    with_boundaries = [chart_parser.song_to_dict(s) for s in chart_parser.parse_docx(str(path), boundaries=boundaries)]
    without = [chart_parser.song_to_dict(s) for s in chart_parser.parse_docx(str(path))]

    assert json.dumps(with_boundaries, sort_keys=True) == json.dumps(without, sort_keys=True)
    assert len(boundaries) == 3 and boundaries == sorted(boundaries)


# R-132 R-134
def test_needs_fixes_starts_with_a_two_line_title_page_and_no_song_is_taken_for_it(tmp_path: Path) -> None:
    docs, out = tmp_path / "docs", tmp_path / "out"
    docs.mkdir()
    _write(docs / "alpha.docx", _bad("Bad One", "Other Artist"), _good("Good One", "Fine Artist"))
    _run(docs, out)
    needs = docs / "NeedsFixes.docx"
    xml = _document_xml(needs)
    assert xml.index(b"Needs Fixes") < xml.index(b"Bad One")
    _owner_fixes_fonts(needs)
    (docs / needs_fixes.ORIGINS_NAME).unlink()   # nothing says where the song came from

    code, report, songs = _run(docs, tmp_path / "out2")

    cleaned = _document_xml(tmp_path / "out2" / "cleaned" / "NeedsFixes.docx")
    assert code == 0 and b"Needs Fixes" not in cleaned and b"Bad One" in cleaned
    assert report["cleanup"]["NeedsFixes.docx"]["title_page_text_lines"] == 2
    assert report["cleanup"]["NeedsFixes.docx"]["title_page_paragraphs"] == 2
    [fixed] = [s for s in songs if s["title"] == "Bad One"]
    # The title page names no Genre: a song with no record falls back to the file name.
    assert (fixed["primary_genre"], fixed["primary_genre_source"]) == ("NeedsFixes", "filename_fallback")
    assert report["held_back_songs"] == []


# R-132
def test_the_report_lists_loaded_songs_with_something_missing(tmp_path: Path) -> None:
    docs, out = tmp_path / "docs", tmp_path / "out"
    docs.mkdir()
    empty = [_heading("Empty Song \u2013 C", None, "Fine Artist"), _paragraph("[Verse]")]   # a key, but no chart lines
    bad_empty = [_heading("Bad Empty \u2013 C", None, "Other Artist")] + _bad("Bad One", "Other Artist")[1:]
    _write(docs / "alpha.docx", _good("Good One", "Fine Artist"), empty, bad_empty)

    code, report, songs = _run(docs, out)

    text = (out / "needs-fixes-report.txt").read_text(encoding="utf-8")
    assert code == 0 and "Loaded, but with something missing" in text
    assert "Empty Song  [alpha.docx]  missing: no_content" in text
    assert "Good One" not in text and "Invented lyric" not in text
    assert "Bad Empty" not in text.split("Loaded, but")[1]   # a held-back song is not listed twice


# R-131 R-132
def test_a_song_with_no_key_or_a_faulty_artist_is_held_back_until_it_is_fixed(tmp_path: Path) -> None:
    docs, out = tmp_path / "docs", tmp_path / "out"
    docs.mkdir()
    keyless = [_heading("Keyless Song", None, "Fine Artist"), _paragraph("[Verse]"),
               _paragraph("C   G"), _paragraph("Invented lyric")]
    odd_artist = [_heading("Odd Artist \u2013 E", None, "/ G Fine Artist")] + _good("Odd Artist", "x")[1:]
    _write(docs / "alpha.docx", _good("Good One", "Fine Artist"), keyless, odd_artist)

    code, report, songs = _run(docs, out)

    assert code == 0 and [s["title"] for s in songs] == ["Good One"]
    held = {h["title"]: h["problems"] for h in report["held_back_songs"]}
    assert any("heading_key_missing" in p for p in held["Keyless Song"])
    assert any("heading_artist_does_not_start_like_a_name" in p for p in held["Odd Artist"])
    assert sorted(s.title for s in chart_parser.parse_docx(str(docs / "NeedsFixes.docx"))) == [
        "Keyless Song", "Odd Artist"]
    assert not any(s["title"] in held for s in songs)


# R-131
def test_an_artist_that_starts_with_a_capo_note_in_brackets_is_not_held_back(tmp_path: Path) -> None:
    docs, out = tmp_path / "docs", tmp_path / "out"
    docs.mkdir()
    _write(docs / "alpha.docx", _good("Capo Song", "(Capo 4) Fine Artist"))

    code, report, songs = _run(docs, out)

    assert code == 0 and report["held_back_songs"] == []
    # the capo note is dropped from the artist, which is the song's identity (R-094)
    assert [(s["title"], s["artist"]) for s in songs] == [("Capo Song", "Fine Artist")]


# R-131 R-132
def test_a_song_with_no_artist_is_held_back_until_it_has_one(tmp_path: Path) -> None:
    docs, out = tmp_path / "docs", tmp_path / "out"
    docs.mkdir()
    nameless = [_heading("Nameless Song \u2013 C"), _paragraph("[Verse]"),
                _paragraph("C   G"), _paragraph("Invented lyric")]
    _write(docs / "alpha.docx", _good("Good One", "Fine Artist"), nameless)

    code, report, songs = _run(docs, out)

    assert code == 0 and [s["title"] for s in songs] == ["Good One"]
    held = {h["title"]: h["problems"] for h in report["held_back_songs"]}
    assert any("heading_artist_missing" in p for p in held["Nameless Song"])
    assert [s.title for s in chart_parser.parse_docx(str(docs / "NeedsFixes.docx"))] == ["Nameless Song"]


# R-094 R-131 R-132
def test_a_duplicate_song_is_copied_to_needs_fixes_marked_for_deletion(tmp_path: Path) -> None:
    docs, out = tmp_path / "docs", tmp_path / "out"
    docs.mkdir()
    _write(docs / "alpha.docx", _good("Dup Song", "Fine Artist"), _good("Alpha Only", "Fine Artist"))
    _write(docs / "beta.docx", _good("DUP song", "fine artist"), _good("Beta Only", "Fine Artist"))

    code, report, songs = _run(docs, out)

    assert code == 0
    assert sorted((s["title"], s["source_document"]) for s in songs) == [
        ("Alpha Only", "alpha.docx"), ("Beta Only", "beta.docx"), ("Dup Song", "alpha.docx")]
    assert [(h["doc"], h["problems"], h["status"]) for h in report["held_back_songs"]] == [
        ("beta.docx", ["duplicate_song (also in alpha.docx)"], "copied to NeedsFixes.docx")]
    copied = chart_parser.parse_docx(str(docs / "NeedsFixes.docx"))
    assert [s.title for s in copied] == ["DELETE DUPLICATE: DUP song"]
    assert "DELETE DUPLICATE" in (out / "needs-fixes-report.txt").read_text(encoding="utf-8")
    # the loader would have stopped the whole batch on this pair; now it is clean
    loader._validate_batch(songs)

    # a rerun changes nothing, and the marked copy never loads, even while it stays in NeedsFixes.docx
    before = (docs / "NeedsFixes.docx").read_bytes()
    code, report, songs_again = _run(docs, tmp_path / "out2")
    assert code == 0 and songs_again == songs
    assert (docs / "NeedsFixes.docx").read_bytes() == before
    assert [(h["doc"], h["status"]) for h in report["held_back_songs"]] == [
        ("NeedsFixes.docx", "still failing in NeedsFixes.docx")]
    assert "delete_this_duplicate" in report["held_back_songs"][0]["problems"][0]

    # the owner deletes the marked song from NeedsFixes.docx: nothing is held back, and beta's copy stays skipped
    _write(docs / "NeedsFixes.docx", _good("Unrelated", "Other Artist"))
    code, report, songs_after = _run(docs, tmp_path / "out3")
    assert code == 0 and report["held_back_songs"] == []
    assert [(s["title"], s["source_document"]) for s in songs_after if s["title"] == "Dup Song"] == [
        ("Dup Song", "alpha.docx")]


# R-094 R-131
def test_a_song_twice_in_one_document_loads_once(tmp_path: Path) -> None:
    docs, out = tmp_path / "docs", tmp_path / "out"
    docs.mkdir()
    _write(docs / "alpha.docx", _good("Twin", "Fine Artist"), _good("Twin", "Fine Artist"))

    code, report, songs = _run(docs, out)

    assert code == 0 and [s["title"] for s in songs] == ["Twin"]
    assert report["held_back_songs"][0]["problems"] == ["duplicate_song (twice in this document)"]
    assert [s.title for s in chart_parser.parse_docx(str(docs / "NeedsFixes.docx"))] == [
        "DELETE DUPLICATE: Twin"]


# R-094 R-131
def test_a_song_already_in_the_library_from_another_document_is_the_one_held_back(tmp_path: Path) -> None:
    docs, out = tmp_path / "docs", tmp_path / "out"
    docs.mkdir()
    _write(docs / "alpha.docx", _good("Dup Song", "Fine Artist"))   # new document, sorts first
    _write(docs / "zeta.docx", _good("Dup Song", "Fine Artist"))    # the library has it from here
    library = {("dup song", "fine artist"): "zeta.docx"}

    code = batch_parse.run(str(docs), str(out), per_doc=False, strict=False, library=library)
    report = json.loads((out / "report.json").read_text(encoding="utf-8"))
    songs = json.loads((out / "songs.json").read_text(encoding="utf-8"))

    assert code == 0
    assert [(s["title"], s["source_document"]) for s in songs] == [("Dup Song", "zeta.docx")]
    assert [(h["doc"], h["problems"]) for h in report["held_back_songs"]] == [
        ("alpha.docx", ["duplicate_song (already in the library from zeta.docx)"])]
    assert [s.title for s in chart_parser.parse_docx(str(docs / "NeedsFixes.docx"))] == [
        "DELETE DUPLICATE: Dup Song"]
