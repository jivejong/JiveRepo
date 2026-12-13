"""fct_intervention_orders resolves slugs that lost their numeric prefix. Runs the
model's own SQL, with refs swapped for small tables."""

import json
import re
from pathlib import Path

import duckdb
import pytest

MODEL = (
    Path(__file__).resolve().parents[1] / "transform/models/marts/fct_intervention_orders.sql"
).read_text(encoding="utf-8")


@pytest.fixture
def resolve():
    from services.triage.store import ensure_table

    con = duckdb.connect()
    ensure_table(con)
    con.execute("create table dim_villains as select unnest(['60-bane', '370-joker']) villain_slug")
    con.execute("create table mart_threat_scores (session_id varchar, threat_score double)")
    sql = re.sub(r"\{\{ (?:ref|source)\((?:'triage', )?'(\w+)'\) \}\}", r"\1", MODEL)

    def run(suspect, alternates, hallucinated):
        con.execute("delete from raw_triage_predictions")
        con.execute(
            "insert into raw_triage_predictions "
            "(order_id, suspected_villain, alternate_suspects, hallucinated_villain) "
            "values ('o', ?, ?, ?)",
            [suspect, json.dumps(alternates), hallucinated],
        )
        rows = con.execute(
            "select suspected_villain, suspected_villain_raw, alternate_suspects, "
            f"villain_slug_malformed, hallucinated_villain from ({sql})"
        ).fetchall()
        assert len(rows) == 1
        suspected, raw, resolved, malformed, still_hallucinated = rows[0]
        return suspected, raw, json.loads(resolved), malformed, still_hallucinated

    return run


def test_a_missing_prefix_is_restored_and_marked(resolve):
    assert resolve("bane", ["joker", "60-bane"], True) == (
        "60-bane",
        "bane",
        ["370-joker", "60-bane"],
        True,
        False,
    )


def test_a_correct_slug_is_untouched(resolve):
    assert resolve("60-bane", [], False) == ("60-bane", "60-bane", [], False, False)


def test_a_name_matching_no_villain_stays_hallucinated(resolve):
    result = resolve("clayface", ["clayface", "joker"], True)
    assert result == ("clayface", "clayface", ["clayface", "370-joker"], False, True)
