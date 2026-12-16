"""raw_triage_predictions: one snapshot per triage run, part of each order's key."""

import json
import re
from types import SimpleNamespace

import duckdb
import httpx
import pytest
from google import genai

from services.simulator.catalog import load_techniques, load_villains
from services.triage import llm as triage_llm
from services.triage import store
from services.triage.__main__ import run_triage
from services.triage.baseline import load_reference_profiles
from services.triage.context import FEATURE_COLUMNS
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


def _fake_genai_client(outcome: dict | str | Exception):
    def generate_content(**_kwargs):
        if isinstance(outcome, Exception):
            raise outcome
        text = json.dumps(outcome) if isinstance(outcome, dict) else outcome
        return SimpleNamespace(
            text=text,
            usage_metadata=SimpleNamespace(prompt_token_count=10, candidates_token_count=20),
        )

    models = SimpleNamespace(generate_content=generate_content)
    return lambda **_kwargs: SimpleNamespace(models=models)


@pytest.fixture
def triage_warehouse():
    con = duckdb.connect()
    con.execute(
        "create table dim_villains (villain_slug varchar, villain_name varchar, archetype varchar, "
        "intelligence int, strength int, speed int, durability int, power int, combat int)"
    )
    con.executemany(
        "insert into dim_villains values (?, ?, ?, ?, ?, ?, ?, ?, ?)",
        [
            [
                v.slug,
                v.name,
                v.archetype,
                v.intelligence,
                v.strength,
                v.speed,
                v.durability,
                v.power,
                v.combat,
            ]
            for v in load_villains().values()
        ],
    )
    con.execute(
        "create table dim_techniques (technique_id varchar, attack_id varchar, "
        "display_name varchar, stage int, detection_signature varchar)"
    )
    con.executemany(
        "insert into dim_techniques values (?, ?, ?, ?, ?)",
        [
            [t.technique_id, t.attack_id, t.display_name, t.stage, t.detection_signature]
            for t in load_techniques()
        ],
    )
    cols = ", ".join(f"{c} double" for c in FEATURE_COLUMNS)
    con.execute(
        f"create table int_session_features_observed (session_id varchar, run_id varchar, {cols})"
    )
    con.execute(
        "create table mart_threat_scores (session_id varchar, run_id varchar, "
        "threat_score double, above_triage_threshold boolean, component_max_path_tier double, "
        "component_enumeration double, component_exploit_evidence double, "
        "component_auth_failure double, component_error_ratio double, "
        "component_regularity double, component_evasion double, component_volume double)"
    )
    con.execute(
        "create table fct_attack_events (session_id varchar, path varchar, received_at varchar, "
        "status_returned int, user_agent varchar, request_body varchar, "
        "source_ip varchar, http_method varchar)"
    )
    con.execute(
        "create table fct_botchat_turns (session_id varchar, turn_number int, speaker varchar, "
        "objective varchar, refused boolean, extracted_intent_flags varchar)"
    )
    ref_id = load_reference_profiles()["session_ids"][0]
    zeros = [0.0] * len(FEATURE_COLUMNS)
    riddle_idx = FEATURE_COLUMNS.index("riddle_param_count")
    placeholders = ", ".join(["?"] * len(FEATURE_COLUMNS))
    for sid, rid, score, above, riddle in [
        (ref_id, "r-ref", 99.0, True, 0.0),
        ("s-above", "r-above", 75.0, True, 2.0),
        ("s-below", "r-below", 20.0, False, 0.0),
    ]:
        row = list(zeros)
        row[riddle_idx] = riddle
        con.execute(
            f"insert into int_session_features_observed values (?, ?, {placeholders})",
            [sid, rid, *row],
        )
        con.execute(
            "insert into mart_threat_scores values (?, ?, ?, ?, 0, 0, 0, 0, 0, 0, 0, 0)",
            [sid, rid, score, above],
        )
    con.execute(
        "insert into fct_attack_events values "
        "('s-above', '/login', '2026-09-16T13:00:00Z', 401, 'ua', null, '192.0.2.1', 'POST')"
    )
    return con


@pytest.mark.parametrize(
    ("api_key", "expected_sources"),
    [(None, ["baseline"]), ("test-key", ["baseline", "llm"])],
    ids=["baseline_only", "with_key"],
)
def test_run_triage_writes_orders_for_selected_sessions(
    triage_warehouse, monkeypatch, capsys, api_key, expected_sources
):
    if api_key is None:
        monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    else:
        monkeypatch.setenv("GEMINI_API_KEY", api_key)
        payload = {
            "threat_level": "high",
            "suspected_villain": "558-riddler",
            "alternate_suspects": [],
            "suspected_archetype": "cerebral",
            "confidence": 0.9,
            "identified_techniques": [],
            "identified_tactics": [],
            "reconstructed_stage_reached": 2,
            "reasoning": "riddle params",
            "in_person_intervention_required": True,
            "recommended_countermeasures": [],
            "attack_pattern_summary": "riddle",
        }
        monkeypatch.setattr(genai, "Client", _fake_genai_client(payload))

    run_triage(triage_warehouse, limit=60)
    out = capsys.readouterr().out

    rows = triage_warehouse.execute(
        "select snapshot_id, session_id, source, suspected_villain, parse_failed "
        "from raw_triage_predictions order by source"
    ).fetchall()
    assert [r[2] for r in rows] == expected_sources
    assert {r[1] for r in rows} == {"s-above"}
    snapshots = {r[0] for r in rows}
    assert len(snapshots) == 1
    snapshot_id = next(iter(snapshots))
    assert re.fullmatch(r"\d{8}T\d{6}Z-top60", snapshot_id)
    assert f"snapshot: {snapshot_id}" in out
    assert all(r[3] == "558-riddler" and r[4] is False for r in rows)


@pytest.mark.parametrize(
    ("outcome", "expected_error"),
    [
        (httpx.ConnectError("vpn dropped"), "vpn dropped"),
        ("not valid json", "could not parse a JSON object"),
    ],
    ids=["transport_error", "parse_error"],
)
def test_run_triage_prints_llm_failure_reason(
    triage_warehouse, monkeypatch, capsys, outcome, expected_error
):
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    monkeypatch.setattr(triage_llm, "TRANSPORT_BACKOFF_S", 0.0)
    monkeypatch.setattr(genai, "Client", _fake_genai_client(outcome))

    run_triage(triage_warehouse, limit=60)
    out = capsys.readouterr().out

    llm_row = triage_warehouse.execute(
        "select parse_failed from raw_triage_predictions where source = 'llm'"
    ).fetchone()
    assert llm_row == (True,)
    assert "llm=parse_failed" in out
    assert "error=" in out and expected_error in out
