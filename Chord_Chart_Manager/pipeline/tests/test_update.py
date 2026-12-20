"""Re-importing an edited document updates songs already in the library (docs/UPDATE_PLAN.md).

The database tests need a scratch database named by PIPELINE_TEST_DATABASE and
initialized with the app migration runner, like the loader tests.
"""

from __future__ import annotations

import json
import os
import re
import uuid
from datetime import datetime, timezone
from urllib.parse import urlsplit, urlunsplit

import psycopg
import pytest
from psycopg.types.json import Jsonb

import chart_parser
import load_songs as loader
from load_songs import load as _load


def load(conn, songs, **options):
    """The update tests below cover --update-existing; the default is tested apart."""
    options.setdefault("update_existing", True)
    return _load(conn, songs, **options)

CURLY = chr(0x2019)
EN_DASH = chr(0x2013)

DOC = {"title": "T", "performance_key": "G", "original_key": None, "alt_key": None,
       "capo_fret": 0, "bpm": None, "bb_structure": None, "chart_source": "A"}


def fields(**changes) -> dict:
    return {**DOC, **changes}


# R-094
def test_match_key_ignores_case_quote_and_dash_style_and_spacing() -> None:
    assert loader.match_key(f"Don{CURLY}t  Stop {EN_DASH} Believin ") == loader.match_key("don't stop - believin")
    assert loader.match_key("Hey Jude") != loader.match_key("Hey Jules")


# R-095 R-096
@pytest.mark.parametrize("document, baseline, library, take, changes, conflicts", [
    # The document did not change the field: app edits and enrichment stay.
    (fields(), fields(), fields(original_key="A", bpm=90, chart_source="edited"), False, {}, []),
    # Only the document changed it: update.
    (fields(chart_source="B"), fields(), fields(), False, {"chart_source": "B"}, []),
    # The library already holds the new value: nothing to write.
    (fields(chart_source="B"), fields(), fields(chart_source="B"), False, {}, []),
    # Both changed, differently: a conflict, library kept.
    (fields(chart_source="B"), fields(), fields(chart_source="C"), False, {}, ["chart_source"]),
    # The document removed a value the library still holds from the baseline: clear it.
    (fields(bpm=None), fields(bpm=90), fields(bpm=90), False, {"bpm": None}, []),
    # The document removed it but the library changed it meanwhile: conflict.
    (fields(bpm=None), fields(bpm=90), fields(bpm=95), False, {}, ["bpm"]),
    # The document adds a value the library already filled differently: conflict.
    (fields(bpm=100), fields(), fields(bpm=98), False, {}, ["bpm"]),
    # No baseline and a blank document value: the library value stays.
    (fields(), None, fields(original_key="A", capo_fret=2), False, {}, []),
    # No baseline and a different non-blank document value: a conflict, never a silent update.
    (fields(performance_key="D"), None, fields(), False, {}, ["performance_key"]),
    # Naming the song settles its conflicts for the document, and only those.
    (fields(chart_source="B", bpm=100), fields(), fields(chart_source="C", bpm=98), True,
     {"chart_source": "B", "bpm": 100}, []),
    (fields(chart_source="B"), fields(), fields(), True, {"chart_source": "B"}, []),
])
def test_three_way_merge_rules(document, baseline, library, take, changes, conflicts) -> None:
    got_changes, got_conflicts, taken, _ = loader.merge_fields(document, baseline, library, take=take)
    if take:
        assert got_conflicts == []
        assert got_changes == changes
    else:
        assert got_changes == changes
        assert got_conflicts == conflicts
        assert taken == []


# R-096
def test_a_conflict_keeps_its_baseline_and_a_taken_or_equal_field_moves_it_forward() -> None:
    _, conflicts, _, kept = loader.merge_fields(fields(chart_source="B"), fields(), fields(chart_source="C"))
    assert conflicts == ["chart_source"] and kept["chart_source"] == "A"
    _, _, taken, moved = loader.merge_fields(fields(chart_source="B"), fields(), fields(chart_source="C"), take=True)
    assert taken == ["chart_source"] and moved["chart_source"] == "B"
    _, _, _, equal = loader.merge_fields(fields(chart_source="B"), fields(), fields(chart_source="B"))
    assert equal["chart_source"] == "B"


# R-093
def test_chart_differences_go_to_a_private_file_and_an_unchanged_run_writes_none(tmp_path) -> None:
    assert loader.write_chart_diffs([], tmp_path) is None
    diffs = [{"kind": "update", "song_id": 7, "title": "T", "artist": "A", "source_document": "d.docx",
              "old": "[Verse]\nold line\n", "new": "[Verse]\nnew line\n"}]
    now = datetime(2026, 12, 1, 15, 4, 5, tzinfo=timezone.utc)
    path = loader.write_chart_diffs(diffs, tmp_path, now)
    assert path.name == "update-diff-20261201-150405.txt"
    text = path.read_text(encoding="utf-8")
    assert "-old line" in text and "+new line" in text and "song 7" in text


# R-101
def test_a_missing_baseline_table_is_reported_with_the_fix() -> None:
    class Cursor:
        def execute(self, *_):
            pass

        def fetchone(self):
            return (None,)

    with pytest.raises(loader.MigrationMissingError, match="Migration 0005"):
        loader._require_baseline_table(Cursor())


# R-096 R-101
@pytest.mark.parametrize("extra", [["--enrich"], ["--take-document", "1"], ["--add-held"], ["--update-existing"]])
def test_record_baseline_refuses_options_that_change_songs(extra, monkeypatch) -> None:
    monkeypatch.setattr("sys.argv", ["load_songs.py", "songs.json", "--record-baseline", *extra])
    assert loader.main() == 2


def test_take_document_needs_song_ids(monkeypatch) -> None:
    monkeypatch.setattr("sys.argv", ["load_songs.py", "songs.json", "--update-existing", "--take-document", "12,abc"])
    assert loader.main() == 2


# R-096
def test_take_document_needs_update_existing(monkeypatch, capsys) -> None:
    monkeypatch.setattr("sys.argv", ["load_songs.py", "songs.json", "--take-document", "12"])
    assert loader.main() == 2
    assert "--update-existing" in capsys.readouterr().err


# ---------------------------------------------------------------- scratch database

def _scratch_database_url() -> str:
    database = os.environ.get("PIPELINE_TEST_DATABASE", "")
    if not re.fullmatch(r"ccm_loader_c1_[a-z0-9_]{1,32}", database):
        raise RuntimeError("Set PIPELINE_TEST_DATABASE to this run's ccm_loader_c1_<suffix> database.")
    base = os.environ.get("DATABASE_URL")
    if not base:
        raise RuntimeError("Compose DATABASE_URL is required for the scratch test.")
    parts = urlsplit(base)
    return urlunsplit((parts.scheme, parts.netloc, f"/{database}", parts.query, parts.fragment))


@pytest.fixture
def conn():
    with psycopg.connect(_scratch_database_url(), autocommit=False) as connection:
        with connection.cursor() as cur:
            cur.execute("SELECT current_database()")
            assert cur.fetchone()[0] == os.environ["PIPELINE_TEST_DATABASE"]
        connection.commit()
        yield connection


def chart(*lines: str) -> str:
    return "[Verse]\n" + "".join(f"{line}\n" for line in lines)


def make_song(title: str, artist: str, source: str, text: str, **metadata) -> dict:
    return {"title": title, "artist": artist, "source_document": source, "chart_source": text,
            "chart_content": chart_parser.parse_ordinary_chart_source(text),
            "parser_diagnostics_version": 1, "warnings": [], **metadata}


TABLES = ("artists", "songs", "song_genres", "song_vibes", "setlist_songs", "song_import_baselines")


def snapshot(conn) -> dict:
    state = {}
    with conn.cursor() as cur:
        for table in TABLES:
            cur.execute(f"SELECT * FROM public.{table}")
            state[table] = sorted(json.dumps(row, default=str, sort_keys=True) for row in cur.fetchall())
    conn.commit()
    return state


def song_row(conn, song_id: int) -> dict:
    with conn.cursor() as cur:
        cur.execute("""SELECT title, performance_key, original_key, alt_key, capo_fret, bpm, bb_structure,
                              chart_source, chart_content, updated_at FROM songs WHERE id=%s""", (song_id,))
        names = ("title", "performance_key", "original_key", "alt_key", "capo_fret", "bpm",
                 "bb_structure", "chart_source", "chart_content", "updated_at")
        row = dict(zip(names, cur.fetchone()))
    conn.commit()
    return row


def baseline(conn, song_id: int):
    with conn.cursor() as cur:
        cur.execute("SELECT fields FROM song_import_baselines WHERE song_id=%s", (song_id,))
        row = cur.fetchone()
    conn.commit()
    return row[0] if row else None


def sql(conn, statement: str, params=None):
    with conn.cursor() as cur:
        cur.execute(statement, params)
        rows = cur.fetchall() if cur.description else None
    conn.commit()
    return rows


def ids_by_title(result: dict) -> dict:
    return {item["title"]: item["song_id"] for item in result["inserted"]}


# R-092 R-104
def test_reimport_updates_only_what_the_document_changed_and_keeps_app_edits_and_enrichment(conn) -> None:
    tag = uuid.uuid4().hex[:8]
    source = f"upd-{tag}.docx"
    artist = f"Update Artist {tag}"
    a, b, c = f"Alpha {tag}", f"Bravo {tag}", f"Charlie {tag}"
    v1 = [make_song(a, artist, source, chart("alpha one"), performance_key="G"),
          make_song(b, f"{artist} B", source, chart("bravo one"), performance_key="C"),
          make_song(c, f"{artist} C", source, chart("charlie one"), performance_key="E")]
    first = load(conn, v1)
    ids = ids_by_title(first)
    assert len(ids) == 3 and all(baseline(conn, i) is not None for i in ids.values())
    assert baseline(conn, ids[a])["chart_source"] == chart("alpha one")

    # Work done in the library since the import: enrichment on Alpha, an app edit to Bravo's chart.
    sql(conn, "UPDATE songs SET bpm=77, original_key='A' WHERE id=%s", (ids[a],))
    sql(conn, "UPDATE songs SET chart_source=%s WHERE id=%s", (chart("bravo edited in the app"), ids[b]))
    setlist_id = sql(conn, "INSERT INTO setlists(name) VALUES (%s) RETURNING id", (f"Gig {tag}",))[0][0]
    sql(conn, "INSERT INTO setlist_songs(setlist_id,song_id,position) VALUES (%s,%s,1)", (setlist_id, ids[a]))
    before = {name: song_row(conn, song_id) for name, song_id in ids.items()}

    # The edited document: Alpha gets a new written key, Charlie a new chart, Bravo is untouched.
    v2 = [make_song(a, artist, source, chart("alpha one"), performance_key="D"),
          v1[1],
          make_song(c, f"{artist} C", source, chart("charlie two"), performance_key="E")]
    state = snapshot(conn)
    preview = load(conn, v2, dry_run=True)
    assert snapshot(conn) == state
    assert preview["counts"]["updates"] == 2 and preview["counts"]["exact_skips"] == 1
    assert preview["counts"]["conflicts"] == 0 and preview["counts"]["proposed_inserts"] == 0
    dumped = json.dumps(preview)
    assert "charlie" not in dumped and "alpha one" not in dumped
    assert {item["song_id"] for item in preview["updates"]} == {ids[a], ids[c]}

    diffs = []
    result = load(conn, v2, diffs=diffs)
    assert result["state"] == "committed" and result["inserted"] == []
    assert [d["song_id"] for d in diffs] == [ids[c]]
    after = {name: song_row(conn, song_id) for name, song_id in ids.items()}
    assert after[a]["performance_key"] == "D"
    assert (after[a]["bpm"], after[a]["original_key"]) == (77, "A")              # enrichment survives
    assert after[b]["chart_source"] == chart("bravo edited in the app")           # app edit survives
    assert after[b]["updated_at"] == before[b]["updated_at"]
    assert after[c]["chart_source"] == chart("charlie two")
    assert after[c]["chart_content"] == chart_parser.parse_ordinary_chart_source(chart("charlie two"))
    assert after[a]["updated_at"] > before[a]["updated_at"] and after[c]["updated_at"] > before[c]["updated_at"]
    assert sql(conn, "SELECT song_id FROM setlist_songs WHERE setlist_id=%s", (setlist_id,)) == [(ids[a],)]
    assert baseline(conn, ids[a])["performance_key"] == "D"
    assert baseline(conn, ids[b])["chart_source"] == chart("bravo one")           # Bravo's baseline is unchanged

    # A second run of the same document changes nothing.
    state = snapshot(conn)
    rerun = load(conn, v2)
    assert rerun["counts"]["updates"] == 0 and rerun["counts"]["exact_skips"] == 3
    assert snapshot(conn) == state


# R-095
def test_an_import_adds_new_songs_and_leaves_existing_ones_as_the_library_has_them(conn) -> None:
    tag = uuid.uuid4().hex[:8]
    source = f"keep-{tag}.docx"
    artist = f"Keep Artist {tag}"
    a, b, new = f"Alpha {tag}", f"Bravo {tag}", f"Delta {tag}"
    v1 = [make_song(a, artist, source, chart("alpha one"), performance_key="G"),
          make_song(b, f"{artist} B", source, chart("bravo one"), performance_key="C")]
    ids = ids_by_title(_load(conn, v1))
    sql(conn, "UPDATE songs SET chart_source=%s, bpm=90 WHERE id=%s", (chart("alpha edited in the app"), ids[a]))
    before = {name: song_row(conn, song_id) for name, song_id in ids.items()}
    baselines = {name: baseline(conn, song_id) for name, song_id in ids.items()}

    # The document changes both songs and gains one: only the new song may reach the library.
    v2 = [make_song(a, artist, source, chart("alpha two"), performance_key="D"),
          make_song(b, f"{artist} B", source, chart("bravo two"), performance_key="E"),
          make_song(new, f"{artist} D", source, chart("delta one"), performance_key="A")]
    preview = _load(conn, v2, dry_run=True)
    assert preview["counts"]["updates"] == 0 and preview["counts"]["conflicts"] == 0
    assert preview["counts"]["exact_skips"] == 2 and preview["counts"]["proposed_inserts"] == 1
    assert preview["counts"]["baseline_records"] == 0
    diffs = []
    result = _load(conn, v2, diffs=diffs)
    assert [item["title"] for item in result["inserted"]] == [new] and diffs == []
    assert {name: song_row(conn, song_id) for name, song_id in ids.items()} == before
    assert {name: baseline(conn, song_id) for name, song_id in ids.items()} == baselines
    assert baseline(conn, result["inserted"][0]["song_id"])["chart_source"] == chart("delta one")

    # The same document again changes nothing.
    state = snapshot(conn)
    again = _load(conn, v2)
    assert again["inserted"] == [] and again["counts"]["exact_skips"] == 3
    assert snapshot(conn) == state


# R-096
def test_a_conflict_keeps_the_library_until_the_song_is_named(conn) -> None:
    tag = uuid.uuid4().hex[:8]
    source, artist = f"conflict-{tag}.docx", f"Conflict Artist {tag}"
    x, y = f"Xray {tag}", f"Yankee {tag}"
    v1 = [make_song(x, artist, source, chart("xray one")), make_song(y, f"{artist} Y", source, chart("yankee one"))]
    ids = ids_by_title(load(conn, v1))
    sql(conn, "UPDATE songs SET chart_source=%s WHERE id=%s", (chart("xray app edit"), ids[x]))
    sql(conn, "UPDATE songs SET chart_source=%s WHERE id=%s", (chart("yankee app edit"), ids[y]))
    v2 = [make_song(x, artist, source, chart("xray document edit")),
          make_song(y, f"{artist} Y", source, chart("yankee document edit"))]
    state = snapshot(conn)

    for _ in range(2):                                     # reported on every run until resolved
        diffs = []
        report = load(conn, v2, diffs=diffs)
        assert report["counts"]["conflicts"] == 2 and report["counts"]["updates"] == 0
        assert {item["song_id"]: item["fields"] for item in report["conflicts"]} == {
            ids[x]: ["chart_source"], ids[y]: ["chart_source"]}
        assert {d["kind"] for d in diffs} == {"conflict"}
        assert snapshot(conn) == state

    result = load(conn, v2, take_document=[ids[x], 999999999])
    assert result["counts"]["updates"] == 1 and result["counts"]["conflicts"] == 1
    assert result["take_document_unused"] == [999999999]
    assert song_row(conn, ids[x])["chart_source"] == chart("xray document edit")
    assert song_row(conn, ids[y])["chart_source"] == chart("yankee app edit")
    assert baseline(conn, ids[x])["chart_source"] == chart("xray document edit")
    assert baseline(conn, ids[y])["chart_source"] == chart("yankee one")

    again = load(conn, v2)
    assert again["counts"]["conflicts"] == 1 and again["counts"]["updates"] == 0


# R-097
def test_a_respelled_title_updates_in_place_and_a_new_title_is_held_as_a_possible_rename(conn) -> None:
    tag = uuid.uuid4().hex[:8]
    source, artist = f"rename-{tag}.docx", f"Rename Artist {tag}"
    straight, other = f"Don't Stop {tag}", f"Other {tag}"
    ids = ids_by_title(load(conn, [make_song(straight, artist, source, chart("dont stop one")),
                                   make_song(other, f"{artist} O", source, chart("other one"))]))

    curly_title = f"Don{CURLY}t Stop {tag}"
    respelled = load(conn, [make_song(curly_title, artist.upper(), source, chart("dont stop one")),
                            make_song(other, f"{artist} O", source, chart("other one"))])
    assert respelled["counts"]["updates"] == 1 and respelled["counts"]["proposed_inserts"] == 0
    assert respelled["updates"][0]["fields"] == {"title": {"old": straight, "new": curly_title}}
    assert song_row(conn, ids[straight])["title"] == curly_title
    assert sql(conn, "SELECT count(*) FROM songs WHERE source_document=%s", (source,)) == [(2,)]

    # A different title is a rename the loader cannot prove: held back, reported, nothing written.
    renamed = [make_song(f"Totally New {tag}", artist, source, chart("brand new words")),
               make_song(other, f"{artist} O", source, chart("other one"))]
    state = snapshot(conn)
    held = load(conn, renamed)
    assert held["counts"]["held"] == 1 and held["counts"]["proposed_inserts"] == 0
    assert held["held"][0]["reason"] == "possible_rename"
    assert held["held"][0]["possible_matches"][0]["song_id"] == ids[straight]
    assert held["counts"]["missing_from_document"] == 1
    assert held["missing_from_document"][0]["song_id"] == ids[straight]
    assert snapshot(conn) == state

    added = load(conn, renamed, add_held=True)
    assert [item["title"] for item in added["inserted"]] == [f"Totally New {tag}"]
    assert sql(conn, "SELECT count(*) FROM songs WHERE source_document=%s", (source,)) == [(3,)]


# R-098
def test_songs_removed_from_a_document_are_reported_and_never_deleted(conn) -> None:
    tag = uuid.uuid4().hex[:8]
    source, artist = f"removed-{tag}.docx", f"Removed Artist {tag}"
    keep, drop = f"Keep {tag}", f"Drop {tag}"
    ids = ids_by_title(load(conn, [make_song(keep, artist, source, chart("keep one")),
                                   make_song(drop, f"{artist} D", source, chart("drop one"))]))
    other_document = make_song(f"Elsewhere {tag}", artist, f"elsewhere-{tag}.docx", chart("elsewhere"))
    load(conn, [other_document])
    state = snapshot(conn)
    report = load(conn, [make_song(keep, artist, source, chart("keep one"))])
    assert [item["song_id"] for item in report["missing_from_document"]] == [ids[drop]]
    assert snapshot(conn) == state                         # nothing deleted; other documents never listed


# R-099
def test_a_missing_primary_genre_is_set_from_the_document_and_an_existing_one_is_never_replaced(conn) -> None:
    tag = uuid.uuid4().hex[:8]
    source, artist = f"genre-{tag}.docx", f"Genre Artist {tag}"
    genre, second = f"Update Genre {tag}", f"Second Genre {tag}"
    sql(conn, "INSERT INTO genres(name) VALUES (%s),(%s)", (genre, second))
    plain, promoted = f"Plain {tag}", f"Promoted {tag}"
    v1 = [make_song(plain, artist, source, chart("plain"), primary_genre=f"Unmanaged {tag}",
                    primary_genre_source="cover_page"),
          make_song(promoted, f"{artist} P", source, chart("promoted"), primary_genre=f"Unmanaged {tag}",
                    primary_genre_source="cover_page", additional_genres=[genre])]
    ids = ids_by_title(load(conn, v1))
    assert sql(conn, "SELECT count(*) FROM song_genres WHERE song_id=ANY(%s) AND is_primary", (list(ids.values()),)) == [(0,)]
    before = {name: song_row(conn, song_id)["updated_at"] for name, song_id in ids.items()}

    v2 = [{**v1[0], "primary_genre": genre}, {**v1[1], "primary_genre": genre}]
    report = load(conn, v2)
    assert report["counts"]["updates"] == 2
    assert all(item["fields"] == {"primary_genre": {"new": genre}} for item in report["updates"])
    rows = sql(conn, """SELECT sg.song_id, g.name, sg.is_primary FROM song_genres sg
                        JOIN genres g ON g.id=sg.genre_id WHERE sg.song_id=ANY(%s) ORDER BY sg.song_id""",
               (list(ids.values()),))
    assert rows == [(ids[plain], genre, True), (ids[promoted], genre, True)]
    assert all(song_row(conn, ids[name])["updated_at"] > before[name] for name in ids)

    v3 = [{**v1[0], "primary_genre": second}, {**v1[1], "primary_genre": second}]
    state = snapshot(conn)
    report = load(conn, v3)
    assert report["counts"]["updates"] == 0
    assert snapshot(conn) == state


# R-101
def test_baselines_can_be_recorded_for_existing_songs_without_changing_them(conn) -> None:
    tag = uuid.uuid4().hex[:8]
    source, artist = f"legacy-{tag}.docx", f"Legacy Artist {tag}"
    clean, edited = f"Clean {tag}", f"Edited {tag}"
    ids = {}
    for title, text in ((clean, chart("clean one")), (edited, chart("edited one"))):
        artist_id = sql(conn, "INSERT INTO artists(name) VALUES (%s) RETURNING id", (f"{artist} {title}",))[0][0]
        ids[title] = sql(conn, """INSERT INTO songs(title,artist_id,performance_key,original_key,chart_source,
                                  chart_content,source_document) VALUES (%s,%s,'G',%s,%s,%s,%s) RETURNING id""",
                         (title, artist_id, "A", text, Jsonb(chart_parser.parse_ordinary_chart_source(text)),
                          source))[0][0]
    sql(conn, "UPDATE songs SET chart_source=%s WHERE id=%s", (chart("edited in the app"), ids[edited]))
    document = [make_song(clean, f"{artist} {clean}", source, chart("clean one"), performance_key="G"),
                make_song(edited, f"{artist} {edited}", source, chart("edited one"), performance_key="G")]

    # Without baselines the library's enriched key is left alone (the document is blank),
    # but a chart that differs is reported, never overwritten.
    report = load(conn, document, dry_run=True)
    assert report["counts"]["exact_skips"] == 1 and report["counts"]["conflicts"] == 1
    assert report["conflicts"][0]["song_id"] == ids[edited]

    state = snapshot(conn)
    recorded = load(conn, document, dry_run=True, record_baseline=True)
    assert recorded["counts"]["baseline_records"] == 2 and snapshot(conn) == state
    load(conn, document, record_baseline=True)
    after = snapshot(conn)
    assert {k: v for k, v in after.items() if k != "song_import_baselines"} == {
        k: v for k, v in state.items() if k != "song_import_baselines"}          # songs untouched
    assert baseline(conn, ids[edited])["chart_source"] == chart("edited one")
    assert load(conn, document, record_baseline=True)["counts"]["baseline_records"] == 0

    final = load(conn, document)
    assert final["counts"]["conflicts"] == 0 and final["counts"]["updates"] == 0
    assert song_row(conn, ids[edited])["chart_source"] == chart("edited in the app")


# R-102
def test_a_failure_rolls_back_updates_and_inserts_together(conn) -> None:
    tag = uuid.uuid4().hex[:8]
    source, artist = f"atomic-{tag}.docx", f"Atomic Artist {tag}"
    old = make_song(f"Pending {tag}", artist, source, chart("pending one"))
    ids = ids_by_title(load(conn, [old]))
    state = snapshot(conn)
    sql(conn, """CREATE FUNCTION public.ccm_upd_test_fail_insert() RETURNS trigger LANGUAGE plpgsql AS $$
                 BEGIN IF NEW.title LIKE 'Failing%%' THEN RAISE EXCEPTION 'test failure'; END IF; RETURN NEW; END $$""")
    sql(conn, "CREATE TRIGGER ccm_upd_test_fail_insert BEFORE INSERT ON songs "
              "FOR EACH ROW EXECUTE FUNCTION public.ccm_upd_test_fail_insert()")
    try:
        with pytest.raises(psycopg.Error, match="test failure"):
            load(conn, [make_song(old["title"], artist, source, chart("pending two")),
                        make_song(f"Failing {tag}", artist, source, chart("never stored"))])
        conn.rollback()
    finally:
        sql(conn, "DROP TRIGGER ccm_upd_test_fail_insert ON songs")
        sql(conn, "DROP FUNCTION public.ccm_upd_test_fail_insert()")
    assert snapshot(conn) == state
    assert song_row(conn, ids[old["title"]])["chart_source"] == chart("pending one")
