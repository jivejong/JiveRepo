"""Loader for validated songs.json produced by batch_parse.py.

New songs are inserted. A song already in the library (same title and artist,
ignoring case, quote style, dash style and spacing, from the same document) is
updated only where the document itself changed since its last import: the
document, the baseline stored at that import and the library are compared
three ways (R-095, R-096). Ambiguous or cross-source matches stop the whole
batch for review. Songs are never deleted.
"""

from __future__ import annotations

import argparse
import difflib
import json
import os
import re
import sys
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

import psycopg
from psycopg.pq import TransactionStatus
from psycopg.types.json import Jsonb

import chart_parser
import enrich_songs

DIAGNOSTICS_VERSION = 1
# The app locks Genre then Vibe names, matching definition rows, then writes
# artists, songs, or assignment rows. The loader follows that same order.
LOCK_TABLES = ("artists", "songs", "song_genres", "song_vibes", "song_import_baselines")
SONG_COLUMNS = (
    "title", "artist_id", "original_key", "performance_key", "preferred_key",
    "alt_key", "capo_fret", "bpm", "release_year", "bb_structure",
    "chart_content", "chart_source", "source_document",
)
# The fields a document may update (R-095). Artist is identity, so it is not
# one of them; preferred key and release year are not read from documents.
MANAGED_FIELDS = (
    "title", "performance_key", "original_key", "alt_key", "capo_fret",
    "bpm", "bb_structure", "chart_source",
)
REPORT_KEYS = (
    ("proposed_inserts", "proposed inserts"),
    ("updates", "updates to existing songs"),
    ("exact_skips", "existing songs left as they are"),
    ("conflicts", "conflicts kept as the library has them"),
    ("held", "held back as possible renames"),
    ("missing_from_document", "library songs missing from the document"),
    ("baseline_records", "baselines to record"),
    ("blocking_collisions", "blocking identity collisions"),
    ("unresolved_categories", "unresolved categories"),
    ("parser_validation_failures", "parser/validation failures"),
)

# Text that differs only in these ways is the same title or artist (R-094).
# Built with chr() so no tool can rewrite an escape inside this source file.
_FOLD = {ord(ch): "'" for ch in map(chr, (0x2018, 0x2019, 0x201A, 0x201B, 0x02BC, 0x2032))}
_FOLD.update({ord(ch): '"' for ch in map(chr, (0x201C, 0x201D, 0x201E, 0x2033))})
_FOLD.update({ord(ch): "-" for ch in map(chr, (0x2010, 0x2011, 0x2012, 0x2013, 0x2014, 0x2212))})


class LoadPreflightError(ValueError):
    """The batch has identity or chart-data blockers and was not written."""


class MigrationMissingError(RuntimeError):
    """The baseline table (migration 0005) has not been applied."""


class ParserValidationError(ValueError):
    def __init__(self, problems: list[str]):
        self.problems = problems
        super().__init__(
            "Input batch rejected before database access. Parser diagnostics or chart validation failed:\n  "
            + "\n  ".join(problems)
        )


@dataclass(frozen=True)
class LoadOptions:
    take_document: frozenset = frozenset()
    add_held: bool = False
    record_baseline: bool = False
    # Off by default: the library is the record of every song it holds, so an
    # import only adds new songs. On, a changed document updates its songs.
    update_existing: bool = False


def match_key(text: str) -> str:
    """Case, quote, dash and spacing insensitive form used to match songs."""
    return re.sub(r"\s+", " ", text.translate(_FOLD)).strip().lower()


def _strict_json_equal(left, right) -> bool:
    if type(left) is not type(right):
        return False
    if isinstance(left, dict):
        return left.keys() == right.keys() and all(
            _strict_json_equal(left[key], right[key]) for key in left
        )
    if isinstance(left, list):
        return len(left) == len(right) and all(
            _strict_json_equal(a, b) for a, b in zip(left, right)
        )
    return left == right


def validate_parser_diagnostics(songs: list[dict]) -> None:
    """Keep the existing parser diagnostics and ordinary-source round trip gate."""
    if not isinstance(songs, list):
        raise ValueError("Input must be a JSON array of song objects.")
    problems = []
    for index, song in enumerate(songs):
        if not isinstance(song, dict):
            problems.append(f"[{index}] song entry is not an object")
            continue
        version = song.get("parser_diagnostics_version")
        if type(version) is not int or version != DIAGNOSTICS_VERSION:
            problems.append(
                f"[{index}] {song.get('title') or '(untitled)'}: missing, malformed, "
                "or unsupported parser_diagnostics_version; re-run batch_parse.py"
            )
            continue
        warnings = song.get("warnings")
        if not isinstance(warnings, list) or any(not isinstance(w, dict) for w in warnings):
            problems.append(f"[{index}] {song.get('title') or '(untitled)'}: malformed parser warnings")
            continue
        primary = song.get("primary_genre")
        identity = (f"{song.get('source_document') or '(unknown document)'} / "
                    f"{song.get('title') or '(untitled)'} / {song.get('artist') or '(unknown artist)'}")
        if primary and song.get("primary_genre_source") not in ("cover_page", "filename_fallback"):
            problems.append(
                f"[{index}] {identity}: primary Genre provenance is missing or invalid; "
                "reparse with the current parser"
            )
        for warning in warnings:
            if warning.get("code") in (
                    "word_tab_placement_unresolved", "plain_text_body_unresolved",
                    "opening_metadata_conflict", "ordered_chord_token_unresolved"):
                code = warning["code"]
                problems.append(
                    f"[{index}] {song.get('source_document') or '(unknown document)'} / "
                    f"{song.get('title') or '(untitled)'} section {warning.get('section', '?')} "
                    f"line {warning.get('line', '?')}: {code} ({warning.get('reason', 'unspecified_reason')})"
                )
        source = song.get("chart_source")
        if source is None:
            # R-090: charts are stored only as ordinary text, so a song needs its source.
            problems.append(f"[{index}] {song.get('title') or '(untitled)'}: chart_source_missing")
            continue
        if not isinstance(source, str):
            problems.append(f"[{index}] {song.get('title') or '(untitled)'}: chart_source_content_mismatch (ordinary_source_not_text)")
            continue
        try:
            derived = chart_parser.parse_ordinary_chart_source(source)
        except Exception:
            problems.append(f"[{index}] {song.get('title') or '(untitled)'}: chart_source_content_mismatch (ordinary_source_parse_failed)")
            continue
        if not _strict_json_equal(derived, song.get("chart_content")):
            problems.append(
                f"[{index}] {song.get('title') or '(untitled)'}: chart_source_content_mismatch "
                "(ordinary_source_parse_back_mismatch; confidence included)"
            )
    if problems:
        raise ParserValidationError(problems)


def _normalized_identity(song: dict) -> tuple[str, str, str | None]:
    title, artist, source = song.get("title"), song.get("artist"), song.get("source_document")
    if not isinstance(title, str) or not title.strip():
        raise ValueError("title must be nonempty text")
    if not isinstance(artist, str) or not artist.strip():
        raise ValueError("artist must be nonempty text")
    if source is not None and not isinstance(source, str):
        raise ValueError("source_document must be text or null")
    # R-094: title and artist match ignoring case, quote and dash style and
    # spacing; source_document is exact and NULL-safe.
    return match_key(title), match_key(artist), source


def _document_fields(song: dict) -> dict:
    """The document-managed values of a song, in the shape the baseline stores."""
    return {
        "title": song["title"],
        "performance_key": song.get("performance_key"),
        "original_key": song.get("original_key"),
        "alt_key": song.get("alt_key"),
        "capo_fret": song.get("capo_fret") or 0,
        "bpm": song.get("bpm"),
        "bb_structure": song.get("bb_structure"),
        "chart_source": song["chart_source"],
    }


def _explicit_categories(song: dict) -> tuple[list[str], list[str], str | None]:
    # R-089: the cover-page Genre, or else the filename Genre, is the primary.
    primary = song.get("primary_genre") or None
    genres = [primary] if primary else []
    extra = song.get("additional_genres", [])
    vibes = song.get("vibes", [])
    if not isinstance(extra, list) or not isinstance(vibes, list):
        raise ValueError("additional_genres and vibes must be arrays when present")
    genres.extend(extra)
    return genres, vibes, primary


def _validate_batch(songs: list[dict]) -> tuple[list[dict], list[dict]]:
    validate_parser_diagnostics(songs)
    prepared = []
    failures = []
    seen: dict[tuple[str, str, str | None], int] = {}
    seen_title_artist: dict[tuple[str, str], tuple[str | None, int]] = {}
    for index, song in enumerate(songs):
        try:
            title, artist, source = _normalized_identity(song)
            identity = (title, artist, source)
            title_artist = (title, artist)
            previous = seen_title_artist.get(title_artist)
            if previous is not None and previous[0] != source:
                raise ValueError(
                    f"cross_source_input_collision (also input index {previous[1]}; "
                    "same normalized title/artist appears with different source_document values)"
                )
            if previous is None:
                seen_title_artist[title_artist] = (source, index)
            if identity in seen:
                raise ValueError(f"duplicate_input_identity (also input index {seen[identity]})")
            seen[identity] = index
            content = song.get("chart_content")
            if not isinstance(content, dict) or not isinstance(content.get("sections"), list):
                raise ValueError("chart_content must contain a sections array")
            for field in ("bpm", "release_year", "capo_fret"):
                value = song.get(field)
                if value is not None and type(value) is not int:
                    raise ValueError(f"{field} must be an integer when present")
            if song.get("bpm") is not None and not 1 <= song["bpm"] <= 32767:
                raise ValueError("bpm must be from 1 to 32767 when present")
            if song.get("release_year") is not None and not 1 <= song["release_year"] <= 32767:
                raise ValueError("release_year must be from 1 to 32767 when present")
            if song.get("capo_fret") is not None and not 0 <= song["capo_fret"] <= 11:
                raise ValueError("capo_fret must be from 0 to 11 when present")
            if "primary_genre_source" in song and song["primary_genre_source"] not in (
                    None, "cover_page", "filename_fallback"):
                raise ValueError("primary_genre_source must be cover_page or filename_fallback")
            genres, vibes, primary_genre = _explicit_categories(song)
            for kind, values in (("Genre", genres), ("Vibe", vibes)):
                for value in values:
                    if not isinstance(value, str) or not value.strip():
                        raise ValueError(f"{kind} labels must be nonempty strings")
            prepared.append({"index": index, "song": song, "title": title, "artist": artist,
                             "source": source, "genres": genres, "vibes": vibes,
                             "primary_genre": primary_genre, "fields": _document_fields(song)})
        except Exception as exc:
            failures.append({"index": index, "title": song.get("title", "(untitled)"),
                             "reason": str(exc)})
    return prepared, failures


def _resolve_artist(cur, artist_name: str):
    cur.execute("SELECT id, name FROM public.artists WHERE lower(name)=lower(%s) ORDER BY id", (artist_name.strip(),))
    rows = cur.fetchall()
    if len(rows) > 1:
        return {"status": "ambiguous", "matches": [{"id": row[0], "name": row[1]} for row in rows]}
    return {"status": "found", "id": rows[0][0], "name": rows[0][1]} if rows else {"status": "new"}


def _resolve_category(cur, category: str, label: str, *, lock=False):
    table = "genres" if category == "Genre" else "vibes"
    normalized = re.sub(r"\s+", " ", label.strip()).lower()
    query = (f"SELECT id, name FROM public.{table} "
             "WHERE lower(regexp_replace(btrim(name), '[[:space:]]+', ' ', 'g'))=lower(%s) ORDER BY id")
    if lock:
        query += " FOR SHARE"
    cur.execute(query, (normalized,))
    rows = cur.fetchall()
    if not rows:
        return {"status": "missing"}
    if len(rows) > 1:
        return {"status": "ambiguous", "matches": [{"id": row[0], "name": row[1]} for row in rows]}
    return {"status": "resolved", "id": rows[0][0], "name": rows[0][1]}


def _lock_matching_definitions(cur, prepared: list[dict]) -> None:
    """Lock matching catalog rows before app song/assignment locks.

    Locking every current matching row in id order mirrors the app's
    definition-row locks and keeps ambiguity stable while the loader takes
    its later table locks.
    """
    table_for = {"Genre": "genres", "Vibe": "vibes"}
    keys = set()
    for entry in prepared:
        for category, labels in (("Genre", entry["genres"]), ("Vibe", entry["vibes"])):
            for label in labels:
                normalized = re.sub(r"\s+", " ", label.strip()).lower()
                keys.add((category, normalized))
    for category, normalized in sorted(keys):
        table = table_for[category]
        cur.execute(
            f"SELECT id FROM public.{table} "
            "WHERE lower(regexp_replace(btrim(name), '[[:space:]]+', ' ', 'g'))=lower(%s) "
            "ORDER BY id",
            (normalized,),
        )
        ids = [row[0] for row in cur.fetchall()]
        if ids:
            cur.execute(f"SELECT id FROM public.{table} WHERE id=ANY(%s) ORDER BY id FOR SHARE",
                        (ids,))
            locked_ids = [row[0] for row in cur.fetchall()]
            if locked_ids != ids:
                raise RuntimeError(f"{category} definitions changed while acquiring catalog locks")


def _require_baseline_table(cur) -> None:
    cur.execute("SELECT to_regclass('public.song_import_baselines')")
    if cur.fetchone()[0] is None:
        raise MigrationMissingError(
            "Migration 0005 (song_import_baselines) is not applied. Restart the app so it "
            "applies pending migrations, then run the import again."
        )


LIBRARY_QUERY = """
    SELECT s.id, s.title, a.id, a.name, s.source_document,
           s.performance_key, s.original_key, s.alt_key, s.capo_fret, s.bpm,
           s.bb_structure, s.chart_source, b.fields,
           EXISTS (SELECT 1 FROM public.song_genres g WHERE g.song_id = s.id AND g.is_primary)
    FROM public.songs s
    JOIN public.artists a ON a.id = s.artist_id
    LEFT JOIN public.song_import_baselines b ON b.song_id = s.id
    ORDER BY s.id"""


def _library_rows(cur) -> list[dict]:
    cur.execute(LIBRARY_QUERY)
    rows = []
    for r in cur.fetchall():
        rows.append({
            "id": r[0], "title": r[1], "artist_id": r[2], "artist": r[3], "source": r[4],
            "fields": {"title": r[1], "performance_key": r[5], "original_key": r[6],
                       "alt_key": r[7], "capo_fret": r[8] or 0, "bpm": r[9],
                       "bb_structure": r[10], "chart_source": r[11]},
            "baseline": r[12], "has_primary": r[13],
        })
    return rows


def _describe_match(row: dict) -> dict:
    return {"id": row["id"], "title": row["title"], "artist_id": row["artist_id"],
            "artist": row["artist"], "source_document": row["source"]}


def _blank(field: str, value) -> bool:
    return value is None or value == "" or (field == "capo_fret" and value == 0)


_MISSING = object()


def merge_fields(document: dict, baseline: dict | None, library: dict, *, take: bool = False):
    """Three-way comparison of one song (R-095, R-096).

    Returns (changes, conflicts, taken, new_baseline): the values to write, the
    fields where the document and the library both moved apart from the
    baseline, the conflicting fields settled for the document, and the baseline
    to store afterwards. A conflict keeps its old baseline, so it is reported
    again until resolved.
    """
    stored = dict(baseline or {})
    new_baseline = dict(stored)
    changes, conflicts, taken = {}, [], []
    for field in MANAGED_FIELDS:
        wanted, current = document[field], library[field]
        if wanted == current:
            new_baseline[field] = wanted
            continue
        if field in stored:
            base = stored[field]
        elif _blank(field, wanted):
            # No baseline and the document says nothing: keep the library value.
            base = wanted
            new_baseline[field] = wanted
        else:
            base = _MISSING
        if base is not _MISSING and wanted == base:
            continue                                   # the document did not change it
        if base is not _MISSING and current == base:
            changes[field] = wanted                    # only the document changed it
            new_baseline[field] = wanted
        elif take:
            changes[field] = wanted
            new_baseline[field] = wanted
            taken.append(field)
        else:
            conflicts.append(field)
    return changes, conflicts, taken, new_baseline


def _rename_candidates(entry: dict, missing: list[dict]) -> list[dict]:
    """Songs of the same document that the document no longer has and that share
    a title, an artist or the chart with a new song (R-094)."""
    chart = entry["fields"]["chart_source"]
    found = []
    for row in missing:
        if row["source"] != entry["source"]:
            continue
        old_chart = (row["baseline"] or {}).get("chart_source")
        if (match_key(row["title"]) == entry["title"] or match_key(row["artist"]) == entry["artist"]
                or chart == old_chart or chart == row["fields"]["chart_source"]):
            found.append(row)
    return found


def _plan_existing(cur, plan: dict, entry: dict, row: dict, identity: dict,
                   options: LoadOptions, lock_definitions: bool) -> None:
    fields = entry["fields"]
    stored = row["baseline"] or {}
    if options.record_baseline:
        merged = {f: stored[f] if f in stored else fields[f] for f in MANAGED_FIELDS}
        if merged != stored:
            plan["baseline_records"].append({
                "report": {**identity, "song_id": row["id"]}, "song_id": row["id"], "fields": merged})
        return
    if not options.update_existing:
        plan["exact_skips"].append(identity)
        return
    changes, conflicts, taken, new_baseline = merge_fields(
        fields, row["baseline"], row["fields"], take=row["id"] in options.take_document)
    if taken:
        plan["take_seen"].add(row["id"])
    if conflicts:
        plan["conflicts"].append({**identity, "song_id": row["id"], "fields": conflicts})
    if "chart_source" in changes or "chart_source" in conflicts:
        plan["chart_diffs"].append({
            "kind": "update" if "chart_source" in changes else "conflict",
            "song_id": row["id"], "title": identity["title"], "artist": identity["artist"],
            "source_document": identity["source_document"],
            "old": row["fields"]["chart_source"] or "", "new": fields["chart_source"]})
    primary = None
    label = entry["primary_genre"]
    if label and not row["has_primary"]:
        # R-099: a song with no primary Genre gets the document's, if it is managed.
        match = _resolve_category(cur, "Genre", label, lock=lock_definitions)
        if match["status"] == "resolved":
            primary = match
        else:
            plan["unresolved_categories"].append({**identity, "category": "Genre",
                                                  "label": label, "reason": match["status"]})
    if changes or primary:
        shown = {f: ({"changed": True} if f == "chart_source" else {"old": row["fields"][f], "new": v})
                 for f, v in changes.items()}
        if primary:
            shown["primary_genre"] = {"new": primary["name"]}
        plan["updates"].append({
            "report": {**identity, "song_id": row["id"], "fields": shown},
            "song_id": row["id"], "set": changes,
            "chart_content": entry["song"]["chart_content"],
            "primary_genre_id": primary["id"] if primary else None})
    elif not conflicts:
        plan["exact_skips"].append({**identity, "song_id": row["id"]})
    if new_baseline != stored:
        plan["baseline_records"].append({
            "report": {**identity, "song_id": row["id"]}, "song_id": row["id"], "fields": new_baseline})


def _plan_insert(cur, plan: dict, entry: dict, identity: dict, lock_definitions: bool) -> None:
    artist_resolution = _resolve_artist(cur, entry["artist_name"])
    if artist_resolution["status"] == "ambiguous":
        plan["blocking_collisions"].append({**identity, "reason": "ambiguous_artist", "matches": artist_resolution["matches"]})
        return
    cats = []
    primary_genre_id = None
    for kind, labels in (("Genre", entry["genres"]), ("Vibe", entry["vibes"])):
        resolved = []
        for label in labels:
            match = _resolve_category(cur, kind, label, lock=lock_definitions)
            if match["status"] == "resolved":
                if kind == "Genre" and label == entry["primary_genre"] and primary_genre_id is None:
                    primary_genre_id = match["id"]
                if all(row["id"] != match["id"] for row in resolved):
                    resolved.append(match)
            else:
                plan["unresolved_categories"].append({**identity, "category": kind,
                                                      "label": label, "reason": match["status"]})
        cats.append(resolved)
    plan["proposed_inserts"].append({**identity, "entry": entry,
                                    "artist_resolution": artist_resolution,
                                    "genres": cats[0], "vibes": cats[1],
                                    "primary_genre_id": primary_genre_id})


def _plan(cur, prepared: list[dict], failures: list[dict], *, lock_definitions=False,
          options: LoadOptions | None = None) -> dict:
    options = options or LoadOptions()
    plan = {"proposed_inserts": [], "updates": [], "exact_skips": [], "conflicts": [], "held": [],
            "missing_from_document": [], "baseline_records": [], "blocking_collisions": [],
            "unresolved_categories": [], "parser_validation_failures": list(failures),
            "chart_diffs": [], "take_seen": set(), "take_unused": []}
    library = _library_rows(cur)
    by_key: dict[tuple[str, str], list[dict]] = {}
    for row in library:
        by_key.setdefault((match_key(row["title"]), match_key(row["artist"])), []).append(row)
    matched_ids: set[int] = set()
    new_entries = []
    for entry in prepared:
        entry["artist_name"] = entry["song"]["artist"].strip()
        rows = by_key.get((entry["title"], entry["artist"]), [])
        exact = [row for row in rows if row["source"] == entry["source"]]
        other = [row for row in rows if row["source"] != entry["source"]]
        identity = {"index": entry["index"], "title": entry["song"].get("title"),
                    "artist": entry["song"].get("artist"), "source_document": entry["source"]}
        if len(exact) > 1:
            plan["blocking_collisions"].append({**identity, "reason": "multiple_exact_database_matches",
                                                 "matches": [_describe_match(row) for row in exact]})
            continue
        if other:
            plan["blocking_collisions"].append({**identity, "reason": "same_title_artist_other_source",
                                                 "matches": [_describe_match(row) for row in other]})
            continue
        if len(rows) > 1:
            plan["blocking_collisions"].append({**identity, "reason": "multiple_database_matches",
                                                 "matches": [_describe_match(row) for row in rows]})
            continue
        if exact:
            matched_ids.add(exact[0]["id"])
            _plan_existing(cur, plan, entry, exact[0], identity, options, lock_definitions)
            continue
        new_entries.append((entry, identity))
    plan["take_unused"] = sorted(options.take_document - plan["take_seen"])
    if options.record_baseline:
        return plan                      # baselines only: no inserts, updates or reports of gaps
    documents = {entry["source"] for entry in prepared if entry["source"] is not None}
    missing = [row for row in library if row["source"] in documents and row["id"] not in matched_ids]
    plan["missing_from_document"] = [
        {"song_id": row["id"], "title": row["title"], "artist": row["artist"],
         "source_document": row["source"]} for row in missing]
    for entry, identity in new_entries:
        candidates = [] if options.add_held else _rename_candidates(entry, missing)
        if candidates:
            plan["held"].append({**identity, "reason": "possible_rename", "possible_matches": [
                {"song_id": row["id"], "title": row["title"], "artist": row["artist"]}
                for row in candidates]})
            continue
        _plan_insert(cur, plan, entry, identity, lock_definitions)
    return plan


def _blocked(plan):
    return bool(plan["blocking_collisions"] or plan["parser_validation_failures"])


def _locked_apply_plan(cur, prepared: list[dict], failures: list[dict], options: LoadOptions) -> dict:
    """Acquire app-compatible locks, then resolve identities/catalog labels."""
    _require_baseline_table(cur)
    _lock_matching_definitions(cur, prepared)
    cur.execute("LOCK TABLE " + ", ".join(f"public.{table}" for table in LOCK_TABLES)
                + " IN SHARE ROW EXCLUSIVE MODE")
    return _plan(cur, prepared, failures, lock_definitions=True, options=options)


def _report(plan, *, state: str) -> dict:
    proposed = [
        {"index": item["index"], "title": item["title"], "artist": item["artist"],
         "source_document": item["source_document"], "artist_action": item["artist_resolution"]["status"],
         "genres": [row["name"] for row in item["genres"]],
         "vibes": [row["name"] for row in item["vibes"]]}
        for item in plan["proposed_inserts"]
    ]
    report = {
        "state": state,
        "proposed_inserts": proposed,
        "updates": [item["report"] for item in plan["updates"]],
        "exact_skips": plan["exact_skips"],
        "conflicts": plan["conflicts"],
        "held": plan["held"],
        "missing_from_document": plan["missing_from_document"],
        "baseline_records": [item["report"] for item in plan["baseline_records"]],
        "blocking_collisions": plan["blocking_collisions"],
        "unresolved_categories": plan["unresolved_categories"],
        "parser_validation_failures": plan["parser_validation_failures"],
        "take_document_unused": plan["take_unused"],
    }
    report["counts"] = {key: len(report[key]) for key, _ in REPORT_KEYS}
    return report


def _insert_song(cur, item: dict) -> int:
    song = item["entry"]["song"]
    artist_id = item["artist_resolution"].get("id")
    if artist_id is None:
        # Multiple new songs may share a new artist in one document. Reuse the
        # row created by the earlier planned insert without an upsert/rename.
        cur.execute("SELECT id FROM public.artists WHERE lower(name)=lower(%s) ORDER BY id", (song["artist"].strip(),))
        rows = cur.fetchall()
        if len(rows) > 1:
            raise LoadPreflightError("artist became ambiguous while inserting")
        if rows:
            artist_id = rows[0][0]
        else:
            cur.execute("INSERT INTO public.artists(name) VALUES (%s) RETURNING id", (song["artist"].strip(),))
            artist_id = cur.fetchone()[0]
    values = {
        "title": song["title"], "artist_id": artist_id,
        "original_key": song.get("original_key"),
        "performance_key": song.get("performance_key"),
        "preferred_key": song.get("preferred_key"), "alt_key": song.get("alt_key"),
        "bpm": song.get("bpm"),
        "release_year": song.get("release_year"),
        "bb_structure": song.get("bb_structure"),
        "chart_content": Jsonb(song["chart_content"]),
        "chart_source": song.get("chart_source"),
        "source_document": item["source_document"],
    }
    columns_ordered = [column for column in SONG_COLUMNS
                       if column != "capo_fret" or "capo_fret" in song]
    if "capo_fret" in song:
        values["capo_fret"] = song["capo_fret"]
    columns = ", ".join(columns_ordered)
    placeholders = ", ".join(f"%({column})s" for column in columns_ordered)
    cur.execute(f"INSERT INTO public.songs ({columns}) VALUES ({placeholders}) RETURNING id", values)
    song_id = cur.fetchone()[0]
    for genre in item["genres"]:
        cur.execute("INSERT INTO public.song_genres(song_id,genre_id,is_primary) VALUES (%s,%s,%s)",
                    (song_id, genre["id"], genre["id"] == item["primary_genre_id"]))
    for vibe in item["vibes"]:
        cur.execute("INSERT INTO public.song_vibes(song_id,vibe_id) VALUES (%s,%s)",
                    (song_id, vibe["id"]))
    _write_baseline(cur, song_id, item["entry"]["fields"])
    return song_id


def _write_baseline(cur, song_id: int, fields: dict) -> None:
    cur.execute(
        """INSERT INTO public.song_import_baselines(song_id, fields) VALUES (%s, %s)
           ON CONFLICT (song_id) DO UPDATE
           SET fields = EXCLUDED.fields, recorded_at = clock_timestamp()""",
        (song_id, Jsonb(fields)))


def _apply_update(cur, item: dict) -> None:
    assignments, values = [], []
    for field, value in item["set"].items():
        if field not in MANAGED_FIELDS:
            raise ValueError("unexpected update field")
        assignments.append(f"{field} = %s")
        values.append(value)
    if "chart_source" in item["set"]:
        assignments.append("chart_content = %s")
        values.append(Jsonb(item["chart_content"]))
    if assignments:
        cur.execute(f"UPDATE public.songs SET {', '.join(assignments)} WHERE id = %s",
                    (*values, item["song_id"]))
    if item["primary_genre_id"]:
        cur.execute("SELECT 1 FROM public.song_genres WHERE song_id=%s AND genre_id=%s",
                    (item["song_id"], item["primary_genre_id"]))
        if cur.fetchone():
            cur.execute("UPDATE public.song_genres SET is_primary=true WHERE song_id=%s AND genre_id=%s",
                        (item["song_id"], item["primary_genre_id"]))
        else:
            cur.execute("INSERT INTO public.song_genres(song_id,genre_id,is_primary) VALUES (%s,%s,true)",
                        (item["song_id"], item["primary_genre_id"]))
        if not assignments:
            # A Genre change is a change to the song: advance its version so devices resync.
            cur.execute("UPDATE public.songs SET updated_at = updated_at WHERE id = %s", (item["song_id"],))


def preview(conn, songs: list[dict], options: LoadOptions | None = None, diffs: list | None = None) -> dict:
    prepared, failures = _validate_batch(songs)
    if conn.info.transaction_status != TransactionStatus.IDLE:
        raise RuntimeError("preview requires an idle connection")
    with conn.transaction():
        with conn.cursor() as cur:
            cur.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY")
            _require_baseline_table(cur)
            plan = _plan(cur, prepared, failures, options=options)
    report = _report(plan, state="blocked" if _blocked(plan) else "preview")
    if _blocked(plan):
        raise LoadPreflightError(json.dumps(report, ensure_ascii=False))
    if diffs is not None:
        diffs.extend(plan["chart_diffs"])
    return report


def load(conn, songs: list[dict], *, dry_run=False, take_document=(), add_held=False,
         record_baseline=False, update_existing=False, diffs: list | None = None) -> dict:
    options = LoadOptions(frozenset(take_document), bool(add_held), bool(record_baseline),
                          bool(update_existing))
    prepared, failures = _validate_batch(songs)
    if conn.info.transaction_status != TransactionStatus.IDLE:
        raise RuntimeError("load requires an idle connection")
    if dry_run:
        return preview(conn, songs, options, diffs)
    with conn.transaction():
        with conn.cursor() as cur:
            cur.execute("SET TRANSACTION ISOLATION LEVEL READ COMMITTED")
            # Match app order: Genre name keys, Vibe name keys, matching
            # definition rows, then artists/songs/assignments. READ COMMITTED
            # makes the planner's next statement see commits made while waiting.
            plan = _locked_apply_plan(cur, prepared, failures, options)
            if _blocked(plan):
                raise LoadPreflightError(json.dumps(_report(plan, state="blocked"), ensure_ascii=False))
            for item in plan["updates"]:
                _apply_update(cur, item)
            for item in plan["baseline_records"]:
                _write_baseline(cur, item["song_id"], item["fields"])
            inserted = []
            for item in plan["proposed_inserts"]:
                inserted.append({"song_id": _insert_song(cur, item),
                                 "title": item["title"], "artist": item["artist"],
                                 "source_document": item["source_document"]})
    report = _report(plan, state="committed")
    report["inserted"] = inserted
    if diffs is not None:
        diffs.extend(plan["chart_diffs"])
    return report


def render_chart_diffs(diffs: list[dict]) -> str:
    lines = ["Chart differences between the library and the document.",
             "This file contains chart text; keep it private.", ""]
    for item in diffs:
        lines.append(f"== {item['kind']}: song {item['song_id']} - {item['title']} / "
                     f"{item['artist']} [{item['source_document']}]")
        lines.extend(difflib.unified_diff(item["old"].splitlines(), item["new"].splitlines(),
                                          "library", "document", lineterm=""))
        lines.append("")
    return "\n".join(lines) + "\n"


def write_chart_diffs(diffs: list[dict], directory: Path, now: datetime | None = None) -> Path | None:
    if not diffs:
        return None
    stamp = (now or datetime.now(timezone.utc)).strftime("%Y%m%d-%H%M%S")
    path = Path(directory) / f"update-diff-{stamp}.txt"
    path.write_text(render_chart_diffs(diffs), encoding="utf-8")
    return path


def _print_report(report: dict, *, dry_run=False):
    counts = report["counts"]
    label = "DRY RUN" if dry_run else "LOAD"
    print(f"{label} {report['state']}")
    for key, title in REPORT_KEYS:
        print(f"  {title}: {counts.get(key, 0)}")
    for key, _ in REPORT_KEYS:
        for row in report.get(key, []):
            print("  " + json.dumps(row, ensure_ascii=False, separators=(",", ":")))
    if report.get("take_document_unused"):
        print("  --take-document IDs that matched no conflicting song: "
              + ", ".join(str(i) for i in report["take_document_unused"]))


def _enrich(conn, songs: list[dict], report_dir: Path, song_ids: list[int] | None = None) -> int:
    # R-105: the songs this load inserted; with --update-existing, every song from the
    # documents in this songs.json.
    documents = sorted({song["source_document"] for song in songs
                        if isinstance(song, dict) and isinstance(song.get("source_document"), str)})
    if song_ids is not None and not song_ids:
        print("Enrichment not run: this load added no new songs.")
        return 0
    try:
        if song_ids is None:
            return enrich_songs.enrich_and_report(conn, documents, report_dir)
        return enrich_songs.enrich_and_report(conn, documents, report_dir, song_ids)
    except Exception as exc:
        conn.rollback()
        sqlstate = getattr(exc, "sqlstate", None)
        detail = f"database error (SQLSTATE {sqlstate})" if isinstance(sqlstate, str) else type(exc).__name__
        print(f"Enrichment stopped: {detail}; details suppressed. The load is committed; "
              "rerun to fill what is still missing.", file=sys.stderr)
        return 1


def _song_ids(text: str) -> list[int]:
    ids = [part.strip() for part in text.split(",") if part.strip()]
    if not all(re.fullmatch(r"[0-9]{1,9}", part) for part in ids):
        raise ValueError("--take-document takes comma-separated song IDs")
    return [int(part) for part in ids]


def main() -> int:
    parser = argparse.ArgumentParser(description="Preview or load new and changed songs from validated songs.json.")
    parser.add_argument("songs_json", help="Path to songs.json from batch_parse")
    parser.add_argument("--dry-run", action="store_true", help="Read-only plan; no rows or sequences are changed")
    parser.add_argument("--database-url", default=os.environ.get("DATABASE_URL"),
                        help="Postgres URL (or set DATABASE_URL)")
    parser.add_argument("--enrich", action="store_true",
                        help="After a committed load, enrich the songs it added, or with --update-existing "
                             "every song from these documents "
                             "(run only after a backup; scripts/import-documents does both)")
    parser.add_argument("--update-existing", action="store_true",
                        help="Also update songs already in the library where their document changed "
                             "(by default an import only adds new songs and leaves existing ones as they are)")
    parser.add_argument("--take-document", default="",
                        help="Comma-separated song IDs whose conflicting fields take the document's values")
    parser.add_argument("--add-held", action="store_true",
                        help="Insert songs held back as possible renames instead of holding them")
    parser.add_argument("--record-baseline", action="store_true",
                        help="Record what these documents say as the baseline of songs already in the "
                             "library, without changing any song (one time, from the originally loaded documents)")
    args = parser.parse_args()
    if args.enrich and args.dry_run:
        print("--enrich cannot be combined with --dry-run", file=sys.stderr)
        return 2
    if args.record_baseline and (args.enrich or args.take_document or args.add_held or args.update_existing):
        print("--record-baseline cannot be combined with --enrich, --take-document, --add-held "
              "or --update-existing", file=sys.stderr)
        return 2
    if args.take_document and not args.update_existing:
        print("--take-document needs --update-existing: by default an import leaves existing songs as they are",
              file=sys.stderr)
        return 2
    try:
        take_document = _song_ids(args.take_document)
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 2
    try:
        with open(args.songs_json, encoding="utf-8") as handle:
            songs = json.load(handle)
        prepared, failures = _validate_batch(songs)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print("PREVIEW blocked" if args.dry_run else "LOAD blocked", file=sys.stderr)
        problems = exc.problems if isinstance(exc, ParserValidationError) else [str(exc)]
        print(f"  parser/validation failures: {len(problems)}", file=sys.stderr)
        for problem in problems:
            print("  " + problem.replace("\n", "\n  "), file=sys.stderr)
        if args.dry_run:
            print("  database connection: not opened", file=sys.stderr)
        return 1
    if not args.database_url:
        print("Set DATABASE_URL or pass --database-url", file=sys.stderr)
        return 2
    conn = psycopg.connect(args.database_url, autocommit=False)
    diffs: list[dict] = []
    try:
        report = load(conn, songs, dry_run=args.dry_run, take_document=take_document,
                      add_held=args.add_held, record_baseline=args.record_baseline,
                      update_existing=args.update_existing, diffs=diffs)
        _print_report(report, dry_run=args.dry_run)
        diff_path = write_chart_diffs(diffs, Path(args.songs_json).parent)
        if diff_path:
            print(f"Chart differences (private, contains chart text): {diff_path}")
        if args.enrich and report.get("state") == "committed":
            added = None if args.update_existing else [item["song_id"] for item in report.get("inserted", [])]
            return _enrich(conn, songs, Path(args.songs_json).parent, added)
        return 0
    except LoadPreflightError as exc:
        try:
            report = json.loads(str(exc))
            _print_report(report, dry_run=args.dry_run)
        except json.JSONDecodeError:
            print(str(exc), file=sys.stderr)
        return 1
    except MigrationMissingError as exc:
        conn.rollback()
        print(str(exc), file=sys.stderr)
        return 1
    except Exception as exc:
        conn.rollback()
        sqlstate = getattr(exc, "sqlstate", None)
        if isinstance(sqlstate, str) and re.fullmatch(r"[0-9A-Z]{5}", sqlstate):
            print(f"Load rolled back: database error (SQLSTATE {sqlstate}); details suppressed.",
                  file=sys.stderr)
        else:
            print(f"Load rolled back: {type(exc).__name__}; details suppressed.", file=sys.stderr)
        return 1
    finally:
        conn.close()


if __name__ == "__main__":
    raise SystemExit(main())
