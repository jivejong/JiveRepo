"""dbt's singular tests that read information_schema, run over small tables.

A test like that passes when the table it guards has no offending column, which
is also what a missing table looks like, so each case is checked here.
"""

import duckdb
import pytest

from tests.dbt_models import TRANSFORM, render

CHAT_GUARD = "tests/assert_chat_features_excluded_from_threat_score.sql"
FUTURE_GUARD = "tests/assert_no_future_timestamps.sql"
UNQUARANTINED_KINDS = {
    "attempt": "stg_attack_attempts",
    "attack_run": "stg_attack_runs",
    "chat_turn": "stg_botchat_turns",
    "counterstrike": "stg_counterstrike_events",
}


def _failures(table_sql: str | None) -> list[str]:
    con = duckdb.connect()
    if table_sql:
        con.execute(table_sql)
    return [row[0] for row in con.execute(render(CHAT_GUARD)).fetchall()]


def test_chat_guard_passes_a_threat_score_without_chat_features():
    assert _failures("create table mart_threat_scores (session_id varchar, score double)") == []


@pytest.mark.parametrize(
    "column", ["chat_turns_completed", "probe_engagement_ratio", "intent_flags_triggered"]
)
def test_chat_guard_fails_on_a_chat_feature(column):
    assert _failures(f"create table mart_threat_scores (score double, {column} double)") == [column]


def test_chat_guard_fails_when_the_table_is_missing():
    assert _failures(None) == ["mart_threat_scores is missing"]


def test_chat_guard_is_ordered_after_the_table_it_reads():
    """Without the dependency, dbt may run the guard before the table is built."""
    sql = (TRANSFORM / CHAT_GUARD).read_text(encoding="utf-8")
    assert "-- depends_on: {{ ref('mart_threat_scores') }}" in sql


def _future_rows(rows: dict[str, tuple[int, bool]]) -> list[str]:
    """The guard's failures, given one row per kind as (minutes ahead of now,
    quarantined). Kinds not named have no rows."""
    con = duckdb.connect()
    tables = {"request": "stg_attack_events", **UNQUARANTINED_KINDS}
    for kind, table in tables.items():
        con.execute(
            f"create table {table} "
            "(event_id varchar, received_at timestamptz, is_quarantined boolean)"
        )
        if kind in rows:
            minutes, quarantined = rows[kind]
            con.execute(
                f"insert into {table} values "
                f"(?, current_timestamp + interval ({minutes}) minute, ?)",
                [kind, quarantined],
            )
    return [row[0] for row in con.execute(render(FUTURE_GUARD)).fetchall()]


def test_future_guard_allows_five_minutes_of_clock_difference():
    assert _future_rows({"request": (4, False), "attempt": (-60, False)}) == []


def test_future_guard_leaves_quarantined_requests_to_the_quarantine():
    """The clock-skew pathology stamps requests an hour ahead on purpose."""
    assert _future_rows({"request": (60, True)}) == []


@pytest.mark.parametrize("kind", ["request", *UNQUARANTINED_KINDS])
def test_future_guard_fails_on_an_unflagged_future_timestamp(kind):
    assert _future_rows({kind: (10, False)}) == [kind]
