"""
batch_parse.py — Run chart_parser across a folder of genre .docx files.

Usage:
    python batch_parse.py INPUT_DIR [-o OUTPUT_DIR] [--per-doc] [--strict]

What it does:
  * Globs INPUT_DIR for *.docx (skips Word lock files like ~$foo.docx).
  * Cleans each doc into a working copy first (cleanup.py, R-134), under
    OUTPUT_DIR/cleaned, and parses the copy. The original is never changed. The
    title page (everything before the first song heading) is dropped from the copy.
  * Parses each doc into songs. Genre resolution, in priority order:
        1. cover-page genre found inside the doc (parser captures it), else
        2. the filename stem  ("Classic Rock.docx" -> "Classic Rock").
    The resolved genre is retained as primary_genre for compatibility, with
    primary_genre_source distinguishing cover-page evidence from the filename
    fallback. The loader only assigns an explicit cover-page Genre.
  * Holds back every song the loader would reject for its chart (R-131). A held-back
    song is left out of songs.json, copied verbatim into NeedsFixes.docx for the owner
    to correct (R-132), and skipped in its own document from then on (R-133).
  * Writes one combined songs.json (array of song dicts). With --per-doc it
    also writes one JSON per source doc.
  * Writes report.json and needs-fixes-report.txt, and prints a human-readable
    summary flagging anything that needs review: docs that produced zero songs,
    songs missing a title/artist/performance key, low-confidence line volume,
    raw passthroughs, and the held-back songs with their causes.

The report is the point: this is the checkpoint before the AI-fill and loader
stages, so it surfaces quirks this run's docs contain that the sample didn't.
"""

from __future__ import annotations

import os
import re
import sys
import glob
import json
import argparse
import traceback
from collections import Counter
from pathlib import Path

import chart_parser as cp
import cleanup
import needs_fixes as nf


TITLE_PAGE_LINES = 2   # a title page is one or two lines of text (owner, 2026-12-18)


def resolve_genre(docx_path: str, songs) -> str | None:
    """Cover-page genre wins; fall back to the filename stem."""
    # If the parser captured a cover-page genre, every song already carries it.
    for s in songs:
        if s.primary_genre:
            return s.primary_genre
    stem = os.path.splitext(os.path.basename(docx_path))[0]
    return stem.strip() or None


def song_stats(song) -> dict:
    lines = [ln for sec in song.chart_content["sections"] for ln in sec["lines"]]
    tc = Counter(ln["type"] for ln in lines)
    low = sum(1 for ln in lines if ln.get("confidence") == "low")
    return {
        "sections": len(song.chart_content["sections"]),
        "lines": len(lines),
        "lyric": tc.get("lyric", 0),
        "progression": tc.get("progression", 0),
        "repeat": tc.get("repeat", 0),
        "raw": tc.get("raw", 0),
        "low_confidence": low,
        "unresolved_word_tab_placement": sum(
            1 for warning in song.warnings
            if warning.get("code") == "word_tab_placement_unresolved"),
        "unresolved_plain_text_body": sum(
            1 for warning in song.warnings
            if warning.get("code") == "plain_text_body_unresolved"),
        "opening_metadata_conflicts": sum(
            1 for warning in song.warnings
            if warning.get("code") == "opening_metadata_conflict"),
        "unresolved_ordered_chord_tokens": sum(
            1 for warning in song.warnings
            if warning.get("code") == "ordered_chord_token_unresolved"),
    }


def missing_fields(song) -> list[str]:
    """Fields whose absence should be flagged for review."""
    miss = []
    if not song.title:
        miss.append("title")
    if not song.artist:
        miss.append("artist")
    if not song.performance_key:
        miss.append("performance_key")
    # A song with no lyric and no progression lines probably mis-parsed.
    st = song_stats(song)
    if st["lyric"] == 0 and st["progression"] == 0:
        miss.append("no_content")
    return miss


def _identity(title, artist) -> tuple[str, str]:
    """Title and artist folded the way the loader matches songs (R-094)."""
    from load_songs import match_key
    return match_key(title or ""), match_key(artist or "")


DUPLICATE_MARK = "DELETE DUPLICATE: "   # put in front of the title of a duplicate copied to NeedsFixes.docx

_ARTIST_STARTS = "'\"(" + chr(0x201C) + chr(0x2018)   # a name may open with a quote, or a capo note in brackets


def _heading_problems(item: dict) -> list[str]:
    """Heading faults the owner asked to hold a song back for (R-131): no title, no key
    after the title, no artist, or an artist that does not start like a name, as when
    a key and a slash chord spill into it."""
    problems = []
    if (item.get("title") or "").startswith(DUPLICATE_MARK.strip()):
        problems.append(f"{item.get('title')}: delete_this_duplicate (the heading says DELETE DUPLICATE; "
                        "delete the song from NeedsFixes.docx)")
    if not (item.get("title") or "").strip():
        problems.append("(untitled): heading_title_missing (no title before the key)")
    if not item.get("performance_key"):
        problems.append(f"{item.get('title')}: heading_key_missing (no key after the title)")
    artist = (item.get("artist") or "").strip()
    if not artist:
        problems.append(f"{item.get('title')}: heading_artist_missing (no artist after the key)")
    elif not (artist[0].isalnum() or artist[0] in _ARTIST_STARTS):
        problems.append(f"{item.get('title')}: heading_artist_does_not_start_like_a_name")
    return problems


def _song_problems(item: dict) -> list[str]:
    """Why a song is held back: the loader would reject its chart, or its heading is
    faulty; empty when neither (R-131)."""
    from load_songs import ParserValidationError, validate_parser_diagnostics
    problems = _heading_problems(item)
    try:
        validate_parser_diagnostics([item])
    except ParserValidationError as exc:
        problems = [re.sub(r"^\[\d+\]\s*", "", problem) for problem in exc.problems] + problems
    return problems


def _duplicate_of(key: tuple[str, str], doc: str, first_seen: dict, library: dict) -> str | None:
    """Where an earlier copy of this song already is, or None. A copy loaded from another
    document wins, then the first copy met in this run; the loader would stop the whole
    batch on either (R-094)."""
    loaded_from = library.get(key)
    if loaded_from and loaded_from != doc:
        return f"already in the library from {loaded_from}"
    first = first_seen.get(key)
    if first:
        return f"also in {first}" if first != doc else "twice in this document"
    return None


def run(input_dir: str, output_dir: str, per_doc: bool, strict: bool,
        library: dict | None = None) -> int:
    """library maps (title key, artist key) to the source document of each song already
    loaded, or is None when the database was not consulted (R-131)."""
    docs = sorted(
        p for p in glob.glob(os.path.join(input_dir, "*.docx"))
        if not os.path.basename(p).startswith("~$")   # Word lock files
    )
    if not docs:
        print(f"No .docx files found in {input_dir!r}", file=sys.stderr)
        return 2
    # NeedsFixes.docx is read first: its songs decide which songs the other documents skip.
    docs.sort(key=lambda p: (os.path.basename(p) != nf.NEEDS_FIXES_NAME, p))

    os.makedirs(output_dir, exist_ok=True)
    folder = Path(input_dir)
    needs_path = folder / nf.NEEDS_FIXES_NAME

    all_songs: list[dict] = []
    doc_reports: list[dict] = []
    flagged: list[dict] = []
    failures: list[dict] = []
    held_back: list[dict] = []
    skipped: list[dict] = []
    to_copy: list[dict] = []

    corpus = Counter()
    cleanup_counts: dict[str, dict[str, int]] = {}
    cleaned_dir = Path(output_dir) / "cleaned"
    cleaned_dir.mkdir(parents=True, exist_ok=True)

    origins = nf.read_origins(folder)
    moved_from = {(o["source_document"], o["title_key"], o["artist_key"]) for o in origins}
    origin_genre = {(o["title_key"], o["artist_key"]): o for o in origins}
    in_needs_fixes: set[tuple[str, str]] = set()   # every song NeedsFixes.docx holds
    first_seen: dict[tuple[str, str], str] = {}    # the document of the first copy of each song

    for original_path in docs:
        name = os.path.basename(original_path)
        path = str(cleaned_dir / name)   # every later step reads the cleaned copy
        is_fix_document = name == nf.NEEDS_FIXES_NAME
        boundaries: list[int] = []
        try:
            cleanup_counts[name] = cleanup.clean_package(Path(original_path), Path(path))
            # The title page is skipped, but its first plain line is still the Genre (R-089).
            # NeedsFixes.docx's own title page names no Genre: its songs carry their origin's.
            cover = None if is_fix_document else cleanup.cover_line(Path(original_path))
            songs = cp.parse_docx(path, cover_genre=cover, boundaries=boundaries)
        except Exception as e:  # a bad doc shouldn't kill the whole run
            failures.append({"doc": name, "error": f"{type(e).__name__}: {e}",
                             "trace": traceback.format_exc().splitlines()[-3:]})
            if strict:
                print(f"FAILED on {name} (strict mode):\n{traceback.format_exc()}",
                      file=sys.stderr)
                return 1
            if is_fix_document:
                print(f"{name} could not be parsed ({type(e).__name__}: {e}); fix it before "
                      "the next run, because the other documents cannot be checked against it.",
                      file=sys.stderr)
                return 1
            doc_reports.append({"doc": name, "songs": 0, "error": True})
            continue

        genre = resolve_genre(path, songs)
        # Keep the historical display/report value while retaining whether it
        # came from the document or only from its filename.
        doc_song_dicts = []
        kept = []   # songs counted in this document's totals (not skipped)
        for position, s in enumerate(songs):
            key = _identity(s.title, s.artist)
            if is_fix_document:
                in_needs_fixes.add(key)
            elif key in in_needs_fixes or (name, *key) in moved_from:
                skipped.append({"doc": name, "title": s.title, "artist": s.artist})
                continue
            kept.append(s)
            explicit_genre = bool(s.primary_genre)
            if not explicit_genre:
                s.primary_genre = genre
            item = cp.song_to_dict(s)
            item["primary_genre_source"] = (
                "cover_page" if explicit_genre else "filename_fallback" if genre else None
            )
            if is_fix_document and key in origin_genre:
                # A song moved here keeps the Genre its own document gave it.
                item["primary_genre"] = origin_genre[key].get("genre")
                item["primary_genre_source"] = origin_genre[key].get("genre_source")
            problems = _song_problems(item)
            twin = _duplicate_of(key, name, first_seen, library or {})
            if twin:
                problems.insert(0, f"duplicate_song ({twin})")
            else:
                first_seen.setdefault(key, name)
            if problems:
                entry = {"doc": name, "title": s.title or "(untitled)", "artist": s.artist,
                         "problems": problems,
                         "status": "still failing in NeedsFixes.docx" if is_fix_document else None}
                held_back.append(entry)
                if not is_fix_document:
                    to_copy.append({"entry": entry, "song": s, "key": key, "path": path,
                                    "duplicate": bool(twin),
                                    "position": position, "boundaries": boundaries,
                                    "genre": item["primary_genre"],
                                    "genre_source": item["primary_genre_source"]})
                continue
            doc_song_dicts.append(item)
        all_songs.extend(doc_song_dicts)

        if per_doc:
            stem = os.path.splitext(name)[0]
            with open(os.path.join(output_dir, f"{stem}.json"), "w",
                      encoding="utf-8") as f:
                json.dump(doc_song_dicts, f, indent=2, ensure_ascii=False)

        # per-doc rollup
        agg = Counter()
        for s in kept:
            st = song_stats(s)
            for k, v in st.items():
                agg[k] += v
            miss = missing_fields(s)
            tab_warnings = [dict(w, doc=name, title=s.title or "(untitled)")
                            for w in s.warnings
                            if w.get("code") == "word_tab_placement_unresolved"]
            body_warnings = [dict(w, doc=name, title=s.title or "(untitled)")
                             for w in s.warnings
                             if w.get("code") == "plain_text_body_unresolved"]
            metadata_warnings = [dict(w, doc=name, title=s.title or "(untitled)")
                                 for w in s.warnings
                                 if w.get("code") == "opening_metadata_conflict"]
            chord_warnings = [dict(w, doc=name, title=s.title or "(untitled)")
                              for w in s.warnings
                              if w.get("code") == "ordered_chord_token_unresolved"]
            if miss or tab_warnings or body_warnings or metadata_warnings or chord_warnings:
                flagged.append({"doc": name, "title": s.title or "(untitled)",
                                "missing": miss,
                                "unresolved_placements": tab_warnings,
                                "unresolved_plain_text_body": body_warnings,
                                "opening_metadata_conflicts": metadata_warnings,
                                "unresolved_ordered_chord_tokens": chord_warnings})
        # fold this doc's totals into the corpus counter
        corpus.update(agg)
        corpus["songs"] += len(kept)

        doc_reports.append({
            "doc": name,
            "genre": genre,
            "songs": len(kept),
            **dict(agg),
        })

    try:
        _copy_held_back(folder, needs_path, to_copy, in_needs_fixes, origins)
    except nf.NeedsFixesError as exc:
        print(f"NeedsFixes.docx was not changed: {exc}", file=sys.stderr)
        return 1

    report = {
        "input_dir": os.path.abspath(input_dir),
        "docs_processed": len(docs),
        "docs_failed": len(failures),
        "total_songs": corpus["songs"],
        "songs_to_load": len(all_songs),
        "corpus_totals": {k: corpus[k] for k in
                          ("lyric", "progression", "repeat", "raw",
                           "low_confidence", "unresolved_word_tab_placement",
                           "unresolved_plain_text_body",
                           "opening_metadata_conflicts",
                           "unresolved_ordered_chord_tokens")},
        "docs": doc_reports,
        "flagged_songs": flagged,
        "held_back_songs": held_back,
        "skipped_in_needs_fixes": skipped,
        "cleanup": cleanup_counts,
        "failures": failures,
    }

    with open(os.path.join(output_dir, "songs.json"), "w",
              encoding="utf-8") as f:
        json.dump(all_songs, f, indent=2, ensure_ascii=False)
    with open(os.path.join(output_dir, "report.json"), "w",
              encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
    _write_needs_fixes_report(os.path.join(output_dir, "needs-fixes-report.txt"),
                              held_back, skipped, flagged, cleanup_counts)

    _print_summary(report)
    return 0


def _copy_held_back(folder: Path, needs_path: Path, to_copy: list[dict],
                    in_needs_fixes: set, origins: list[dict]) -> None:
    """Copy each newly held-back song into NeedsFixes.docx (R-132) and record where
    it came from (R-133). Raises NeedsFixesError, changing nothing, if a copy would
    not parse exactly like its source."""
    fresh = [c for c in to_copy if c["key"] not in in_needs_fixes]
    for c in to_copy:
        if c["key"] in in_needs_fixes:
            c["entry"]["status"] = "already in NeedsFixes.docx"
    if not fresh:
        return
    lock = folder / ("~$" + nf.NEEDS_FIXES_NAME)
    if lock.exists():
        raise nf.NeedsFixesError(
            f"{nf.NEEDS_FIXES_NAME} is open in Word (found {lock.name}); close it and run again")

    new_origins = list(origins)
    by_doc: dict[str, list[dict]] = {}
    for c in fresh:
        by_doc.setdefault(c["path"], []).append(c)
    for path, group in by_doc.items():
        xml = nf.read_document(Path(path))
        body = nf.scan_body(xml)
        spans = nf.song_spans(group[0]["boundaries"], body.paragraphs)
        pieces, copied = [], []
        for c in group:
            piece = nf.song_bytes(xml, body, spans[c["position"]])
            if c["duplicate"]:
                piece = _mark_duplicate(piece)
                c["copy_key"] = _identity(DUPLICATE_MARK + (c["song"].title or ""), c["song"].artist)
            problem = nf.copy_problem(piece) if piece else "no_heading_text_to_mark_as_duplicate"
            if problem:
                c["entry"]["status"] = f"not copied: {problem}"
                continue
            c["entry"]["status"] = "copied to NeedsFixes.docx"
            pieces.append(piece)
            copied.append(c)
        if not pieces:
            continue
        staged = nf.stage_append(needs_path, Path(path), pieces)
        try:
            _verify_copies(staged, copied)
            nf.commit_append(staged, needs_path)
        finally:
            nf.discard_append(staged)
        for c in copied:
            in_needs_fixes.add(c["key"])
            new_origins.append({
                "source_document": os.path.basename(path),
                "title_key": c["key"][0], "artist_key": c["key"][1],
                "genre": c["genre"], "genre_source": c["genre_source"],
                "reasons": c["entry"]["problems"]})
        nf.write_origins(folder, new_origins)


def _mark_duplicate(piece: bytes) -> bytes | None:
    """The song with DELETE DUPLICATE in front of its title, so the owner sees in Word that
    it is to be deleted, not fixed. None when the heading has no text to put it in."""
    first = re.search(rb"<w:t(?: [^>]*)?>", piece)
    if first is None:
        return None
    return (piece[:first.start()] + b'<w:t xml:space="preserve">' + DUPLICATE_MARK.encode("utf-8")
            + piece[first.end():])


def _verify_copies(staged: Path, copied: list[dict]) -> None:
    """Each copied song must parse in the new file exactly as it does in its source."""
    boundaries: list[int] = []
    songs = cp.parse_docx(str(staged), boundaries=boundaries)
    found = {_identity(s.title, s.artist): s for s in songs}

    def shape(song):
        return (song.chart_content, song.chart_source, song.performance_key,
                sorted((w.get("code"), str(w.get("section")), str(w.get("line")), w.get("reason"))
                       for w in song.warnings))

    for c in copied:
        twin = found.get(c.get("copy_key", c["key"]))
        if twin is None or shape(twin) != shape(c["song"]):
            raise nf.NeedsFixesError(
                f"the copy of {c['song'].title!r} from {os.path.basename(c['path'])} does not "
                "parse like its source, so nothing was written")


def _write_needs_fixes_report(path: str, held_back: list[dict], skipped: list[dict],
                              flagged: list[dict], cleanup_counts: dict) -> None:
    """One plain-text list of everything that needs a look, and why. It never holds
    chart text. It is rewritten on every run, so it always shows the current state."""
    lines = ["Songs held back from the load. Fix them in pipeline/docs/NeedsFixes.docx and run again.",
             f"Held back: {len(held_back)}.  Skipped here because NeedsFixes.docx has them: {len(skipped)}.",
             ""]
    if any(h["problems"][0].startswith("duplicate_song") for h in held_back):
        lines[0] += (" A duplicate song is copied there too, with DELETE DUPLICATE in front of its"
                     " title: delete that song from NeedsFixes.docx (or delete its other copy).")
    for h in held_back:
        lines.append(f"{h['title']} - {h['artist'] or '(no artist)'}  [{h['doc']}]  {h['status']}")
        lines.extend(f"    {problem}" for problem in h["problems"])
    held = {(h["doc"], h["title"]) for h in held_back}
    loaded = [f for f in flagged if f["missing"] and (f["doc"], f["title"]) not in held]
    if loaded:
        lines.append("")
        lines.append(f"Loaded, but with something missing ({len(loaded)}). Fix them in their own document:")
        lines.extend(f"    {f['title']}  [{f['doc']}]  missing: {', '.join(f['missing'])}" for f in loaded)
    long_title_pages = {doc: c["title_page_text_lines"] for doc, c in cleanup_counts.items()
                        if c.get("title_page_text_lines", 0) > TITLE_PAGE_LINES}
    if long_title_pages:
        lines.append("")
        lines.append(f"Title pages with more than {TITLE_PAGE_LINES} lines of text. Everything before the first "
                     "song heading was dropped, so check that the first song is still there:")
        lines.extend(f"    {doc}: {n} lines" for doc, n in long_title_pages.items())
    if skipped:
        lines.append("")
        lines.append("Skipped in their own documents (NeedsFixes.docx has them):")
        lines.extend(f"    {s['title']} - {s['artist'] or '(no artist)'}  [{s['doc']}]" for s in skipped)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines) + "\n")


def _print_summary(report: dict) -> None:
    print("=" * 64)
    print(f"  BATCH PARSE SUMMARY")
    print("=" * 64)
    print(f"  Docs processed : {report['docs_processed']}"
          f"   (failed: {report['docs_failed']})")
    print(f"  Total songs    : {report['total_songs']}")
    print(f"  To load        : {report['songs_to_load']}"
          f"   (held back: {len(report['held_back_songs'])}, "
          f"skipped, in NeedsFixes.docx: {len(report['skipped_in_needs_fixes'])})")
    ct = report["corpus_totals"]
    print(f"  Lines          : {ct['lyric']} lyric, {ct['progression']} prog, "
          f"{ct['repeat']} repeat, {ct['raw']} raw")
    print(f"  Low-confidence : {ct['low_confidence']} space-aligned lines "
          f"(review target)")
    print(f"  Unresolved Word tab placements: "
          f"{ct['unresolved_word_tab_placement']} (song held back)")
    print(f"  Unresolved plain-text bodies: "
          f"{ct['unresolved_plain_text_body']} (song held back)")
    print(f"  Opening metadata conflicts: "
          f"{ct['opening_metadata_conflicts']} (song held back)")
    print(f"  Unresolved ordered chord tokens: "
          f"{ct['unresolved_ordered_chord_tokens']} (song held back)")
    print("-" * 64)
    print("  Cleanup (working copies; the documents are not changed):")
    for doc, counts in report["cleanup"].items():
        done = ", ".join(f"{rule} {n}" for rule, n in counts.items() if n) or "nothing to clean"
        print(f"    {doc}: {done}")
    long_title_pages = [doc for doc, counts in report["cleanup"].items()
                        if counts.get("title_page_text_lines", 0) > TITLE_PAGE_LINES]
    for doc in long_title_pages:
        print(f"  WARNING: {doc} dropped {report['cleanup'][doc]['title_page_text_lines']} lines of text "
              f"as its title page (more than {TITLE_PAGE_LINES}); check that its first song is still there.")
    print("-" * 64)
    print("  Per doc:")
    for d in report["docs"]:
        if d.get("error"):
            print(f"    ✗ {d['doc']:32} PARSE FAILED")
            continue
        print(f"    • {d['doc']:32} {d['songs']:3} songs  "
              f"genre={d.get('genre')!r}")
    if report["held_back_songs"]:
        print("-" * 64)
        print(f"  ⚠ {len(report['held_back_songs'])} songs held back, not loaded "
              "(see needs-fixes-report.txt):")
        for h in report["held_back_songs"][:40]:
            print(f"      [{h['doc'][:20]:20}] {h['title'][:34]:34} {h['status']}")
        if len(report["held_back_songs"]) > 40:
            print(f"      … and {len(report['held_back_songs']) - 40} more")
    if report["flagged_songs"]:
        print("-" * 64)
        print(f"  ⚠ {len(report['flagged_songs'])} songs flagged for review:")
        for f in report["flagged_songs"][:40]:
            all_warnings = (f.get("unresolved_placements", [])
                            + f.get("unresolved_plain_text_body", [])
                            + f.get("opening_metadata_conflicts", [])
                            + f.get("unresolved_ordered_chord_tokens", []))
            codes = sorted({w["code"] for w in all_warnings})
            detail = (f"missing: {', '.join(f['missing'])}"
                      if f["missing"] else "")
            if codes:
                refs = ", ".join(
                    f"s{w['section']}/l{w['line']}:{w['reason']}"
                    for w in all_warnings)
                detail += ("; " if detail else "") + \
                    f"unresolved: {', '.join(codes)} ({refs})"
            print(f"      [{f['doc'][:20]:20}] {f['title'][:34]:34} {detail}")
        if len(report["flagged_songs"]) > 40:
            print(f"      … and {len(report['flagged_songs']) - 40} more "
                  f"(see report.json)")
    if report["failures"]:
        print("-" * 64)
        print(f"  ✗ {len(report['failures'])} docs failed to parse:")
        for fl in report["failures"]:
            print(f"      {fl['doc']}: {fl['error']}")
    print("=" * 64)


def _library_sources(database_url: str | None) -> dict | None:
    """The source document of every song already in the library, read only. None, with a
    note, when there is no database to ask, so duplicates are then judged within this run."""
    if not database_url:
        return None
    try:
        import psycopg
        from load_songs import match_key
        with psycopg.connect(database_url) as conn:
            conn.read_only = True
            with conn.cursor() as cur:
                cur.execute("SELECT s.title, a.name, s.source_document FROM public.songs s "
                            "JOIN public.artists a ON a.id = s.artist_id")
                return {(match_key(t), match_key(a)): src for t, a, src in cur.fetchall()}
    except Exception as exc:   # the loader reports a database problem itself
        print(f"Note: the library was not consulted for duplicates ({type(exc).__name__}).",
              file=sys.stderr)
        return None


def main() -> int:
    ap = argparse.ArgumentParser(description="Batch-parse chord chart docs.")
    ap.add_argument("input_dir", help="Folder containing genre .docx files")
    ap.add_argument("-o", "--output-dir", default="parsed_out",
                    help="Where to write songs.json + report.json")
    ap.add_argument("--per-doc", action="store_true",
                    help="Also write one JSON file per source doc")
    ap.add_argument("--strict", action="store_true",
                    help="Abort on the first doc that fails to parse")
    args = ap.parse_args()
    return run(args.input_dir, args.output_dir, args.per_doc, args.strict,
               library=_library_sources(os.environ.get("DATABASE_URL")))


if __name__ == "__main__":
    raise SystemExit(main())
