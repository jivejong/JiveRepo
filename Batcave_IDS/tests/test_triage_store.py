"""raw_triage_predictions: one snapshot per triage run, part of each order's key."""

import json
import re
from types import SimpleNamespace

import duckdb
import pytest

from services.triage import store
from services.triage.store import (
    ensure_table,
    new_snapshot_id,
    write_baseline_order,
    write_llm_order,
)


def _baseline(con, snapshot_id, session_id="s1", suspect="60-bane"):
    write_baseline_order(
        con,
        session_id,
        "run-1",
        snapshot_id=snapshot_id,
        suspected_villain=suspect,
        alternate_suspects=["370-joker"],
        confidence=0.9,
        technique_predictions=[],
        id_map={},
        archetype="brute",
    )


def _llm_result():
    return SimpleNamespace(
        prompt_version="v1",
        model_name="a-model",
        parsed={"suspected_villain": "370-joker", "confidence": 0.4, "reasoning": "because"},
        parse_failed=False,
        hallucinated_villain=False,
        hallucinated_technique_count=2,
        latency_ms=12.5,
        input_tokens=100,
        output_tokens=20,
    )


def _rows(con):
    return con.execute(
        "select order_id, snapshot_id, suspected_villain from raw_triage_predictions "
        "order by order_id"
    ).fetchall()


@pytest.fixture
def con():
    return duckdb.connect()


def test_each_snapshot_keeps_its_own_row_for_a_session(con):
    _baseline(con, "first", suspect="60-bane")
    _baseline(con, "second", suspect="370-joker")
    assert _rows(con) == [
        ("first:s1:baseline", "first", "60-bane"),
        ("second:s1:baseline", "second", "370-joker"),
    ]


def test_the_same_snapshot_twice_overwrites(con):
    _baseline(con, "first", suspect="60-bane")
    _baseline(con, "first", suspect="370-joker")
    assert _rows(con) == [("first:s1:baseline", "first", "370-joker")]


def test_a_table_from_before_snapshots_is_backfilled_once(con):
    old_schema = store._SCHEMA.replace(",\n    snapshot_id varchar", "")
    assert old_schema != store._SCHEMA
    con.execute(old_schema)
    con.execute(
        "insert into raw_triage_predictions (order_id, suspected_villain) "
        "values ('s1:baseline', '60-bane')"
    )

    ensure_table(con)
    _baseline(con, "new")
    ensure_table(con)

    assert _rows(con) == [
        ("new:s1:baseline", "new", "60-bane"),
        ("s1:baseline", "legacy", "60-bane"),
    ]


def test_writes_land_in_the_right_columns_whatever_their_order(con):
    columns = re.findall(r"^    (\w+) (\w+)", store._SCHEMA, flags=re.MULTILINE)
    reordered = ", ".join(f"{name} {kind}" for name, kind in reversed(columns))
    con.execute(f"create table raw_triage_predictions ({reordered})")

    _baseline(con, "snap")
    write_llm_order(con, "s1", "run-1", _llm_result(), snapshot_id="snap")

    baseline, llm = con.execute(
        "select snapshot_id, session_id, run_id, source, suspected_villain, confidence, "
        "identified_tactics, parse_failed, hallucinated_technique_count, output_tokens "
        "from raw_triage_predictions order by source"
    ).fetchall()
    assert baseline == ("snap", "s1", "run-1", "baseline", "60-bane", 0.9, "[]", False, 0, None)
    assert llm == ("snap", "s1", "run-1", "llm", "370-joker", 0.4, json.dumps([]), False, 2, 20)


def test_a_snapshot_id_names_the_time_and_the_kind_of_run():
    assert re.fullmatch(r"\d{8}T\d{6}Z-strat3", new_snapshot_id("strat3"))
