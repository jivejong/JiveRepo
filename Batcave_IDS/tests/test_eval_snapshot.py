"""The evaluation reads one snapshot of predictions. Runs the models' own SQL over
small tables, then `eval` on the result."""

from pathlib import Path

import duckdb
import jinja2
import pytest

from services.triage.__main__ import run_eval
from services.triage.store import write_baseline_order

TRANSFORM = Path(__file__).resolve().parents[1] / "transform"
MODELS = (
    "fct_intervention_orders",
    "int_eval_snapshot",
    "fct_triage_evaluations",
    "fct_technique_evaluations",
    "mart_detection_coverage",
)


def _render(path: str, variables: dict) -> str:
    template = jinja2.Environment().from_string((TRANSFORM / path).read_text(encoding="utf-8"))
    return template.render(
        ref=lambda name: name,
        source=lambda _source, name: name,
        config=lambda **_: "",
        var=lambda name, default=None: variables.get(name, default),
    )


def _build(con, **variables) -> None:
    for model in MODELS:
        sql = _render(f"models/marts/{model}.sql", variables)
        con.execute(f"create or replace table {model} as {sql}")


def _predict(con, snapshot_id: str, run_id: str, issued_at: str) -> None:
    write_baseline_order(
        con,
        f"session-{run_id}",
        run_id,
        snapshot_id=snapshot_id,
        suspected_villain="60-bane",
        alternate_suspects=[],
        confidence=0.9,
        technique_predictions=[],
        id_map={},
        archetype="brute",
    )
    con.execute(
        "update raw_triage_predictions set issued_at = ? where snapshot_id = ?",
        [issued_at, snapshot_id],
    )


def _ids(con, model: str) -> list[str]:
    """The snapshots whose orders reached an evaluation model."""
    return [
        r[0]
        for r in con.execute(
            f"select distinct o.snapshot_id from {model} as e "
            "inner join fct_intervention_orders as o on e.order_id = o.order_id order by 1"
        ).fetchall()
    ]


def _one_row_test_failures(con) -> list:
    return con.execute(_render("tests/assert_eval_snapshot_is_one_row.sql", {})).fetchall()


@pytest.fixture
def con():
    con = duckdb.connect()
    con.execute("create table dim_villains as select '60-bane' as villain_slug")
    con.execute("create table mart_threat_scores (session_id varchar, threat_score double)")
    con.execute(
        "create table dim_techniques as select 'brute_force' as technique_id, "
        "'T1110' as attack_id, 'TA0006' as attack_tactic_id, 'high' as observability"
    )
    con.execute("create table stg_attack_attempts (run_id varchar, technique_id varchar)")
    con.execute(
        "create table fct_attack_runs "
        "(run_id varchar, villain_slug varchar, archetype varchar, session_source varchar)"
    )
    for run_id, source in (("r1", "headless"), ("r2", "headless"), ("r3", "console")):
        con.execute(
            "insert into fct_attack_runs values (?, '60-bane', 'brute', ?)", [run_id, source]
        )
    _predict(con, "older", "r1", "2026-12-01 10:00:00")
    _predict(con, "newer", "r1", "2026-12-02 10:00:00")
    _predict(con, "console", "r3", "2026-12-03 10:00:00")
    _build(con)
    return con


def test_the_latest_triage_run_is_scored_and_never_the_console_one(con):
    assert con.execute("select snapshot_id from int_eval_snapshot").fetchall() == [("newer",)]
    assert _ids(con, "fct_triage_evaluations") == ["newer"]
    assert _ids(con, "fct_technique_evaluations") == ["newer"]
    assert _one_row_test_failures(con) == []


def test_the_var_overrides_the_latest_run(con):
    _build(con, eval_snapshot="older")
    assert con.execute("select snapshot_id from int_eval_snapshot").fetchall() == [("older",)]
    assert _ids(con, "fct_triage_evaluations") == ["older"]
    assert _ids(con, "fct_technique_evaluations") == ["older"]


def test_console_predictions_alone_give_no_snapshot_and_pass_the_test(con):
    con.execute("delete from raw_triage_predictions where snapshot_id != 'console'")
    _build(con)
    assert con.execute("select count(*) from int_eval_snapshot").fetchone() == (0,)
    assert _one_row_test_failures(con) == []


def test_the_test_fails_when_predictions_exist_but_no_snapshot_is_chosen(con):
    con.execute("delete from int_eval_snapshot")
    assert _one_row_test_failures(con) == [(0,)]


def test_eval_names_the_snapshot_and_its_n_first(con, capsys):
    run_eval(con)
    assert capsys.readouterr().out.startswith("=== Snapshot newer: baseline n=1 ===")


def test_eval_fails_on_orders_with_no_attack_run(con, capsys):
    _predict(con, "newer", "gone", "2026-12-02 10:00:00")
    _build(con)
    with pytest.raises(SystemExit) as exit_info:
        run_eval(con)
    assert exit_info.value.code == 1
    out = capsys.readouterr()
    assert "1 orders in snapshot newer have no fct_attack_runs row" in out.err
    assert "Task 1" not in out.out


def test_allow_orphans_warns_and_reports_the_rest(con, capsys):
    _predict(con, "newer", "gone", "2026-12-02 10:00:00")
    _build(con)
    run_eval(con, allow_orphans=True)
    out = capsys.readouterr().out
    assert "warning: 1 orders in snapshot newer" in out
    assert "Task 1" in out


def test_eval_refuses_a_snapshot_the_tables_were_not_built_for(con, capsys):
    with pytest.raises(SystemExit):
        run_eval(con, snapshot="older")
    assert "make eval SNAPSHOT=older" in capsys.readouterr().err
    run_eval(con, snapshot="newer")


def test_eval_names_the_real_snapshots_when_asked_for_one_with_no_orders(con, capsys):
    _build(con, eval_snapshot="typo")
    with pytest.raises(SystemExit):
        run_eval(con)
    assert "the warehouse has: console, newer, older" in capsys.readouterr().err
