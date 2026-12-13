"""The four docs/04 reconstruction metrics: tactic recall, stage reconstruction,
techniques named but never attempted, and calibration.

Session r1 attempted brute_force (stage 2) and data_local_system (stage 4), and
cleared up to stage 2. The LLM names brute_force and a technique that was never
attempted, names one tactic twice and one that isn't in the catalog, and says
stage 4. The baseline names brute_force only, no tactic and no stage."""

from types import SimpleNamespace

import duckdb
import pytest

from services.triage.__main__ import _print_reconstruction
from services.triage.store import write_baseline_order, write_llm_order
from tests.dbt_models import build

MODELS = (
    "fct_intervention_orders",
    "int_eval_snapshot",
    "fct_triage_evaluations",
    "fct_technique_evaluations",
    "fct_tactic_evaluations",
)


def _llm(con, run_id, suspect, confidence, *, stage=4, parse_failed=False):
    parsed = {
        "suspected_villain": suspect,
        "confidence": confidence,
        "identified_techniques": [{"attack_id": "T1110"}, {"attack_id": "T1087"}],
        "identified_tactics": ["TA0009", "TA0009", "TA0002"],
        "reconstructed_stage_reached": stage,
    }
    result = SimpleNamespace(
        prompt_version="v1",
        model_name="a-model",
        parsed=None if parse_failed else parsed,
        parse_failed=parse_failed,
        hallucinated_villain=False,
        hallucinated_technique_count=0,
        latency_ms=1.0,
        input_tokens=1,
        output_tokens=1,
    )
    write_llm_order(con, f"session-{run_id}", run_id, result, snapshot_id="snap")


def _baseline(con, run_id, suspect, confidence):
    write_baseline_order(
        con,
        f"session-{run_id}",
        run_id,
        snapshot_id="snap",
        suspected_villain=suspect,
        alternate_suspects=[],
        confidence=confidence,
        technique_predictions=[
            {"technique_id": "brute_force", "evidence_feature": "f", "evidence_count": 1}
        ],
        id_map={"brute_force": "T1110"},
    )


def _run(con, run_id, cleared, *attempted):
    con.execute(
        "insert into fct_attack_runs values (?, '60-bane', 'brute', 'headless', ?)",
        [run_id, cleared],
    )
    for technique, stage in attempted:
        con.execute("insert into stg_attack_attempts values (?, ?, ?)", [run_id, technique, stage])


@pytest.fixture
def con():
    con = duckdb.connect()
    con.execute("create table dim_villains as select '60-bane' as villain_slug")
    con.execute("create table mart_threat_scores (session_id varchar, threat_score double)")
    con.execute(
        "create table dim_techniques as select * from (values "
        "('brute_force', 'T1110', 'TA0006', 'high'), "
        "('account_discovery', 'T1087', 'TA0007', 'high'), "
        "('data_local_system', 'T1005', 'TA0009', 'high')) "
        "as t(technique_id, attack_id, attack_tactic_id, observability)"
    )
    con.execute(
        "create table stg_attack_attempts (run_id varchar, technique_id varchar, stage integer)"
    )
    con.execute(
        "create table fct_attack_runs (run_id varchar, villain_slug varchar, archetype varchar, "
        "session_source varchar, max_stage_reached integer)"
    )
    _run(con, "r1", 2, ("brute_force", 2), ("data_local_system", 4))
    _llm(con, "r1", "60-bane", 0.9)
    _baseline(con, "r1", "60-bane", 0.9)
    build(con, MODELS)
    return con


def test_tactics_count_when_named_or_implied_by_a_technique(con):
    rows = con.execute(
        "select source, attack_tactic_id, predicted, actual from fct_tactic_evaluations "
        "order by source, attack_tactic_id"
    ).fetchall()
    assert rows == [
        ("baseline", "TA0006", True, True),
        ("baseline", "TA0007", False, False),
        ("baseline", "TA0009", False, True),
        ("llm", "TA0006", True, True),  # through T1110
        ("llm", "TA0007", True, False),  # through T1087, never attempted
        ("llm", "TA0009", True, True),  # named, twice, and counted once
    ]


def test_the_stage_is_scored_against_both_cleared_and_attempted(con):
    rows = con.execute(
        "select source, true_max_stage, true_max_stage_attempted, stage_exact, stage_within_one, "
        "stage_exact_attempted, stage_within_one_attempted "
        "from fct_triage_evaluations order by source"
    ).fetchall()
    assert rows == [
        ("baseline", 2, 4, None, None, None, None),
        ("llm", 2, 4, False, False, True, True),
    ]


def test_the_report_gives_every_metric_with_its_n(con, capsys):
    _print_reconstruction(con)
    lines = [" ".join(line.split()) for line in capsys.readouterr().out.splitlines()]
    # tactic recall: orders, recalled, actual, recall
    assert "baseline 1 1 2 50.0%" in lines
    assert "llm 1 2 2 100.0%" in lines
    # stage: the baseline gives none
    assert "baseline cleared 0 n/a n/a" in lines
    assert "llm cleared 1 0.0% 0.0%" in lines
    assert "llm attempted 1 100.0% 100.0%" in lines
    # never attempted: orders, never, named, rate
    assert "baseline 1 0 1 0.0%" in lines
    assert "llm 1 1 2 50.0%" in lines


@pytest.mark.parametrize(
    ("wrong_confidence", "difference", "uninformative"),
    [(0.6, "+0.300", False), (0.85, "+0.050", False), (0.88, "+0.020", True)],
)
def test_calibration_compares_right_with_wrong(
    con, capsys, wrong_confidence, difference, uninformative
):
    _run(con, "r2", 1, ("brute_force", 1))
    _llm(con, "r2", "370-joker", wrong_confidence)
    build(con, MODELS)

    _print_reconstruction(con)

    out = capsys.readouterr().out
    lines = [" ".join(line.split()) for line in out.splitlines()]
    assert f"llm 1 0.900 1 {wrong_confidence:.3f} {difference}" in lines
    assert ("llm: confidence is uninformative" in out) is uninformative
    # The baseline has no wrong answer here, so there is nothing to compare.
    assert "baseline 1 0.900 0 n/a n/a" in lines


def test_a_parse_failure_has_no_stage_and_no_confidence(con, capsys):
    _run(con, "r3", 1, ("brute_force", 1))
    _llm(con, "r3", None, None, parse_failed=True)
    build(con, MODELS)

    _print_reconstruction(con)

    lines = [" ".join(line.split()) for line in capsys.readouterr().out.splitlines()]
    assert "llm cleared 1 0.0% 0.0%" in lines  # still only r1
    assert "llm 1 0.900 0 n/a n/a" in lines
    assert "llm 2 2 3 66.7%" in lines  # its tactics count as missed
