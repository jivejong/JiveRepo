"""CLI for `make triage` and `make eval` (docs/04, docs/06 Phase 6).

`triage`: selects sessions at or above the triage threshold from
`mart_threat_scores`, runs the rule-based baseline on every one of them, and
additionally runs the LLM when `GEMINI_API_KEY` is set - the documented
zero-credential path (docs/04's Configuration section) means baseline-only is
never an error, just what happens without a key.

Each `triage` run writes one new snapshot of predictions.

`eval`: prints the tiered evaluation tables docs/04 asks for, straight from
the dbt evaluation marts, for the one snapshot they were built for. It fails if
any of that snapshot's orders has no attack run to be scored against. Read-only -
run `triage` (and `dbt build`) first.
"""

from __future__ import annotations

import argparse
import logging
import os
import sys
from pathlib import Path

import duckdb

from services.triage.baseline import (
    classify_techniques,
    classify_villain,
    load_reference_profiles,
    villain_archetype_map,
)
from services.triage.context import FEATURE_COLUMNS, build_session_context
from services.triage.prompt import PROMPT_VERSION, build_system_prompt
from services.triage.store import (
    ensure_table,
    new_snapshot_id,
    technique_id_to_attack_id,
    write_baseline_order,
    write_llm_order,
)

log = logging.getLogger("triage")

DEFAULT_WAREHOUSE = Path("data/warehouse.duckdb")
DEFAULT_LIMIT = 60
# docs/04: if mean confidence is the same on right and wrong answers, say so.
# A gap smaller than this counts as the same.
CALIBRATION_MIN_GAP = 0.05


def _select_sessions(
    con: duckdb.DuckDBPyConnection, limit: int, reference_ids: list[str]
) -> list[tuple[str, str]]:
    """Sessions at or above the triage threshold (mart_threat_scores already
    applies docs/02's triage_threshold var), highest score first. This is the
    PRODUCTION trigger (docs/04, Phase 7's Dagster asset uses the same
    predicate) - deliberately narrow, because that's the point of a
    threshold. Sessions triaged before are selected again: each run writes its
    own snapshot, so an earlier run's orders are left as they were.

    `reference_ids` (the baseline's own reference sessions) are skipped: every
    order written here is scored by the evaluation marts, and scoring the
    baseline on sessions it was built from would be self-grading."""
    return con.execute(
        """
        select session_id, run_id from mart_threat_scores
        where above_triage_threshold and not list_contains(?::varchar[], session_id)
        order by threat_score desc
        limit ?
        """,
        [reference_ids, limit],
    ).fetchall()


def _select_stratified_sessions(
    con: duckdb.DuckDBPyConnection, per_villain: int, reference_ids: list[str]
) -> list[tuple[str, str]]:
    """`per_villain` sessions from EACH of the twelve villains, regardless of
    threat_score - for evaluation breadth, not the production trigger.

    Needed because the two purposes conflict: only 7 of 12 villains ever
    produce a session above the triage threshold on this corpus (docs/02's
    calibration note materializing at scale - Catwoman's mean threat_score is
    the lowest of all twelve and never crosses it). The production trigger is
    correctly narrow; scoring attribution and technique reconstruction fairly
    across the whole roster needs the other five villains too, or the
    evaluation would silently inherit the same blind spot the threshold has.
    Skips `reference_ids` for the reason `_select_sessions` gives, and console
    sessions because the evaluation marts drop them: one picked here would use up
    a villain's slot, and an LLM call, for a result that is never scored.
    """
    return con.execute(
        """
        select session_id, run_id from (
            select
                t.session_id, t.run_id,
                row_number() over (
                    partition by r.villain_slug order by t.threat_score desc
                ) as rn
            from mart_threat_scores as t
            inner join fct_attack_runs as r on t.run_id = r.run_id
            where r.session_source = 'headless'
                and not list_contains(?::varchar[], t.session_id)
        )
        where rn <= ?
        """,
        [reference_ids, per_villain],
    ).fetchall()


def _feature_dict(con: duckdb.DuckDBPyConnection, session_id: str) -> dict:
    row = con.execute(
        f"select {', '.join(FEATURE_COLUMNS)} from int_session_features_observed "
        "where session_id = ?",
        [session_id],
    ).fetchone()
    return dict(zip(FEATURE_COLUMNS, row, strict=True))


def run_triage(
    con: duckdb.DuckDBPyConnection, limit: int, stratified_per_villain: int | None = None
) -> None:
    ensure_table(con)
    profiles = load_reference_profiles()
    reference_ids = profiles["session_ids"]
    if stratified_per_villain:
        sessions = _select_stratified_sessions(con, stratified_per_villain, reference_ids)
        print(f"stratified selection: up to {stratified_per_villain} sessions per villain")
    else:
        sessions = _select_sessions(con, limit, reference_ids)
    if not sessions:
        print("no sessions selected - nothing to do")
        return

    kind = f"strat{stratified_per_villain}" if stratified_per_villain else f"top{limit}"
    snapshot_id = new_snapshot_id(kind)
    print(f"snapshot: {snapshot_id}")

    id_map = technique_id_to_attack_id(con)
    archetypes = villain_archetype_map(con)

    gemini_key = os.environ.get("GEMINI_API_KEY", "").strip()
    llm_client = None
    system_prompt = None
    known_villains: set[str] = set()
    known_attack_ids: set[str] = set()
    if gemini_key:
        from google import genai

        llm_client = genai.Client(api_key=gemini_key)
        system_prompt = build_system_prompt(con)
        known_villains = {
            r[0] for r in con.execute("select villain_slug from dim_villains").fetchall()
        }
        known_attack_ids = {
            r[0] for r in con.execute("select attack_id from dim_techniques").fetchall()
        }
        print(f"GEMINI_API_KEY present - running LLM (prompt {PROMPT_VERSION}) + baseline")
    else:
        print("no GEMINI_API_KEY - running baseline only (docs/04's zero-credential path)")

    for i, (session_id, run_id) in enumerate(sessions, 1):
        features = _feature_dict(con, session_id)

        predicted, alternates, confidence = classify_villain(features, profiles)
        techniques = classify_techniques(features)
        write_baseline_order(
            con,
            session_id,
            run_id,
            suspected_villain=predicted,
            alternate_suspects=alternates,
            confidence=confidence,
            technique_predictions=techniques,
            id_map=id_map,
            archetype=archetypes.get(predicted),
            snapshot_id=snapshot_id,
        )

        status = f"[{i}/{len(sessions)}] {session_id[:8]} baseline={predicted}"

        if llm_client is not None:
            from services.triage.llm import triage_session

            context = build_session_context(con, session_id)
            result = triage_session(
                llm_client,
                system_prompt,
                context,
                known_villains,
                known_attack_ids,
                prompt_version=PROMPT_VERSION,
            )
            write_llm_order(con, session_id, run_id, result, snapshot_id=snapshot_id)
            llm_guess = (
                "parse_failed"
                if result.parse_failed
                else (result.parsed or {}).get("suspected_villain")
            )
            status += f" llm={llm_guess} ({result.latency_ms:.0f}ms)"

        print(status)

    con.commit()
    print(f"\nwrote orders for {len(sessions)} sessions to snapshot {snapshot_id}")


def _fail(message: str) -> None:
    print(message, file=sys.stderr)
    raise SystemExit(1)


def _eval_snapshot(con: duckdb.DuckDBPyConnection, requested: str | None) -> str | None:
    """The snapshot the evaluation tables were built for (int_eval_snapshot), or
    None when there is nothing to evaluate. `requested` must match it: the tables
    hold one snapshot, so printing them under another's name would be wrong."""
    built = con.execute(
        "select count(*) from information_schema.tables where table_name = 'int_eval_snapshot'"
    ).fetchone()[0]
    if not built:
        _fail("no int_eval_snapshot table in the warehouse - run `make transform` first")
    row = con.execute("select snapshot_id from int_eval_snapshot").fetchone()
    chosen = row[0] if row else None
    if requested is not None and requested != chosen:
        _fail(
            f"the evaluation tables are built for snapshot {chosen}, not {requested} - "
            f"run `make eval SNAPSHOT={requested}`"
        )
    return chosen


def _print_snapshot(con: duckdb.DuckDBPyConnection, snapshot_id: str) -> None:
    counts = con.execute(
        "select source, count(*) from fct_intervention_orders "
        "where snapshot_id = ? group by source order by source",
        [snapshot_id],
    ).fetchall()
    if not counts:
        known = con.execute(
            "select distinct snapshot_id from fct_intervention_orders order by 1"
        ).fetchall()
        _fail(
            f"no orders in snapshot {snapshot_id} - "
            f"the warehouse has: {', '.join(r[0] for r in known)}"
        )
    per_source = ", ".join(f"{source} n={n}" for source, n in counts)
    print(f"=== Snapshot {snapshot_id}: {per_source} ===")


def _check_eval_boundary(
    con: duckdb.DuckDBPyConnection, snapshot_id: str, allow_orphans: bool
) -> None:
    """Phase 10: fct_triage_evaluations/fct_technique_evaluations filter to
    session_source='headless', so a console session's prediction never shifts
    these numbers - a deliberate exclusion. Their inner join to fct_attack_runs
    also drops any order whose run_id has no matching row at all, which is an
    accidental lineage gap (docs/ENGINEERING_LOG.md, "raw_triage_predictions's snapshot-identity
    gap bit a fourth time"). The two are counted separately, and the second one
    stops the evaluation: it once turned n=36 into n=28 without a word."""
    total, excluded_console, orphaned = con.execute(
        """
        select
            count(*),
            count(*) filter (where r.session_source != 'headless'),
            count(*) filter (where r.run_id is null)
        from fct_intervention_orders as o
        left join fct_attack_runs as r on o.run_id = r.run_id
        where o.snapshot_id = ?
        """,
        [snapshot_id],
    ).fetchone()
    print(
        f"\n=== Eval boundary: {total} orders total, "
        f"{excluded_console} deliberately excluded (non-headless session_source), "
        f"{orphaned} unexpectedly dropped (no matching fct_attack_runs row) ==="
    )
    if not orphaned:
        return
    message = (
        f"{orphaned} orders in snapshot {snapshot_id} have no fct_attack_runs row, "
        "so they are missing from every table below"
    )
    if not allow_orphans:
        _fail(f"{message}. Pass --allow-orphans to evaluate the rest anyway.")
    print(f"warning: {message}")


def _print_attribution_table(con: duckdb.DuckDBPyConnection) -> None:
    print("\n=== Task 1: Attribution ===")
    print(
        f"{'source':10} {'n':>5} {'exact':>8} {'top_3':>8} {'archetype':>10}"
        f" {'parse_fail':>11} {'bad_slug':>9}"
    )
    for row in con.execute(
        """
        select
            o.source,
            count(*) as n,
            avg(case when e.exact_match then 1.0 else 0.0 end) as exact_rate,
            avg(case when e.top_3_match then 1.0 else 0.0 end) as top3_rate,
            avg(case when e.archetype_match then 1.0 else 0.0 end) as archetype_rate,
            avg(case when o.parse_failed then 1.0 else 0.0 end) as parse_fail_rate,
            avg(case when o.villain_slug_malformed then 1.0 else 0.0 end) as bad_slug_rate
        from fct_triage_evaluations as e
        inner join fct_intervention_orders as o on e.order_id = o.order_id
        group by o.source
        order by o.source
        """
    ).fetchall():
        source, n, exact, top3, arch, pf, bad = row
        print(f"{source:10} {n:>5} {exact:>7.1%} {top3:>7.1%} {arch:>9.1%} {pf:>10.1%} {bad:>8.1%}")
    print("(random baselines: exact 8.3%, top_3 25.0%, archetype ~20%)")
    print("(bad_slug: suspect named without its numeric prefix - resolved before scoring)")


def _print_confusion_matrix(con: duckdb.DuckDBPyConnection, source: str) -> None:
    print(f"\n=== Confusion matrix ({source}): true_villain -> suspected_villain (count) ===")
    rows = con.execute(
        """
        select e.true_villain, e.suspected_villain, count(*)
        from fct_triage_evaluations as e
        inner join fct_intervention_orders as o on e.order_id = o.order_id
        where o.source = ? and not o.parse_failed
        group by 1, 2 order by 1, 3 desc
        """,
        [source],
    ).fetchall()
    by_true: dict[str, list] = {}
    for true_v, pred_v, n in rows:
        by_true.setdefault(true_v, []).append((pred_v, n))
    for true_v in sorted(by_true):
        preds = ", ".join(f"{p}={n}" for p, n in sorted(by_true[true_v], key=lambda x: -x[1]))
        print(f"  {true_v:20} -> {preds}")


def _print_technique_table(con: duckdb.DuckDBPyConnection) -> None:
    print("\n=== Task 2: Technique reconstruction ===")
    print(f"{'source':10} {'precision':>10} {'recall':>8} {'f1':>6} {'unknown_ids_per_order':>22}")
    for row in con.execute(
        """
        select
            o.source,
            sum(case when e.outcome_class = 'true_positive' then 1 else 0 end) as tp,
            sum(case when e.outcome_class = 'false_positive' then 1 else 0 end) as fp,
            sum(case when e.outcome_class = 'false_negative' then 1 else 0 end) as fn,
            avg(o.hallucinated_technique_count) as mean_hallucinations
        from fct_technique_evaluations as e
        inner join fct_intervention_orders as o on e.order_id = o.order_id
        group by o.source
        order by o.source
        """
    ).fetchall():
        source, tp, fp, fn, halluc = row
        precision = tp / (tp + fp) if (tp + fp) else 0.0
        recall = tp / (tp + fn) if (tp + fn) else 0.0
        f1 = 2 * precision * recall / (precision + recall) if (precision + recall) else 0.0
        print(f"{source:10} {precision:>9.1%} {recall:>7.1%} {f1:>5.2f} {halluc:>22.2f}")


def _rate(value: float | None) -> str:
    return "n/a" if value is None else f"{value:.1%}"


def _print_tactic_recall(con: duckdb.DuckDBPyConnection) -> None:
    print("\nTactic-level recall (named as a tactic, or through one of its techniques)")
    print(f"{'source':10} {'orders':>6} {'recalled':>9} {'actual':>7} {'recall':>7}")
    for source, orders, recalled, actual in con.execute(
        """
        select
            source,
            count(distinct order_id),
            count(*) filter (where predicted and actual),
            count(*) filter (where actual)
        from fct_tactic_evaluations
        group by source
        order by source
        """
    ).fetchall():
        recall = _rate(recalled / actual if actual else None)
        print(f"{source:10} {orders:>6} {recalled:>9} {actual:>7} {recall:>7}")


def _print_stage_reconstruction(con: duckdb.DuckDBPyConnection) -> None:
    print("\nStage reconstruction, against the highest stage cleared and the highest attempted")
    print("(the prompt asks for the stage 'reached' without saying which it means)")
    print(f"{'source':10} {'truth':10} {'n':>4} {'exact':>7} {'within_one':>11}")
    rows = con.execute(
        """
        select
            source,
            count(stage_exact),
            avg(stage_exact::int),
            avg(stage_within_one::int),
            count(stage_exact_attempted),
            avg(stage_exact_attempted::int),
            avg(stage_within_one_attempted::int)
        from fct_triage_evaluations
        group by source
        order by source
        """
    ).fetchall()
    for source, *values in rows:
        for truth, (n, exact, within) in zip(
            ("cleared", "attempted"), (values[:3], values[3:]), strict=True
        ):
            print(f"{source:10} {truth:10} {n:>4} {_rate(exact):>7} {_rate(within):>11}")


def _print_never_attempted(con: duckdb.DuckDBPyConnection) -> None:
    print("\nNamed but never attempted (share of the catalog techniques an order named)")
    print(f"{'source':10} {'orders':>6} {'never':>6} {'named':>6} {'rate':>7}")
    for source, orders, never, named in con.execute(
        """
        select
            source,
            count(distinct order_id),
            count(*) filter (where predicted and not actual),
            count(*) filter (where predicted)
        from fct_technique_evaluations
        group by source
        order by source
        """
    ).fetchall():
        rate = _rate(never / named if named else None)
        print(f"{source:10} {orders:>6} {never:>6} {named:>6} {rate:>7}")


def _print_calibration(con: duckdb.DuckDBPyConnection) -> None:
    print("\nCalibration: mean confidence on exact-correct and incorrect attributions")
    print(
        f"{'source':10} {'correct':>7} {'mean':>6} {'incorrect':>9} {'mean':>6} {'difference':>11}"
    )
    uninformative = []
    for source, n_right, right, n_wrong, wrong in con.execute(
        """
        select
            source,
            count(*) filter (where exact_match),
            avg(confidence) filter (where exact_match),
            count(*) filter (where not exact_match),
            avg(confidence) filter (where not exact_match)
        from fct_triage_evaluations
        where confidence is not null
        group by source
        order by source
        """
    ).fetchall():
        # Rounded so that 0.85 - 0.80 is 0.05, not 0.04999999999999993.
        gap = None if right is None or wrong is None else round(right - wrong, 4)
        cells = [
            "n/a" if value is None else f"{value:{spec}}"
            for value, spec in ((right, ".3f"), (wrong, ".3f"), (gap, "+.3f"))
        ]
        print(f"{source:10} {n_right:>7} {cells[0]:>6} {n_wrong:>9} {cells[1]:>6} {cells[2]:>11}")
        if gap is not None and gap < CALIBRATION_MIN_GAP:
            uninformative.append(source)
    for source in uninformative:
        print(f"{source}: confidence is uninformative (difference under {CALIBRATION_MIN_GAP})")
    print("(baseline confidence is 1/(1+distance), or 0.9 on a hard rule, not a probability:")
    print(" compare within a source, not across sources)")


def _print_reconstruction(con: duckdb.DuckDBPyConnection) -> None:
    print("\n=== Reconstruction ===")
    _print_tactic_recall(con)
    _print_stage_reconstruction(con)
    _print_never_attempted(con)
    _print_calibration(con)


def _print_detection_coverage(con: duckdb.DuckDBPyConnection) -> None:
    print("\n=== mart_detection_coverage: recall by observability tier (the headline result) ===")
    header = (
        f"{'tier':18} {'techniques':>10} {'reachable':>9} {'attempts':>8} "
        f"{'source':>10} {'recall':>7}"
    )
    print(header)
    for row in con.execute(
        """
        select coverage_tier, techniques, reachable_techniques, attempts, source, recall
        from mart_detection_coverage
        where source is not null
        order by coverage_tier, source
        """
    ).fetchall():
        tier, techniques, reachable, attempts, source, recall = row
        recall_s = f"{recall:.1%}" if recall is not None else "n/a"
        print(f"{tier:18} {techniques:>10} {reachable:>9} {attempts:>8} {source:>10} {recall_s:>7}")


def run_eval(
    con: duckdb.DuckDBPyConnection, snapshot: str | None = None, allow_orphans: bool = False
) -> None:
    n_orders = con.execute("select count(*) from fct_intervention_orders").fetchone()[0]
    if n_orders == 0:
        print("no intervention orders - run `make triage` first")
        return
    snapshot_id = _eval_snapshot(con, snapshot)
    if snapshot_id is None:
        print("only console predictions so far - run `make triage` first")
        return
    _print_snapshot(con, snapshot_id)
    _check_eval_boundary(con, snapshot_id, allow_orphans)
    _print_attribution_table(con)
    for source in ("baseline", "llm"):
        exists = con.execute(
            "select count(*) from fct_intervention_orders where source = ? and snapshot_id = ?",
            [source, snapshot_id],
        ).fetchone()[0]
        if exists:
            _print_confusion_matrix(con, source)
    _print_technique_table(con)
    _print_reconstruction(con)
    _print_detection_coverage(con)


def run_coverage(con: duckdb.DuckDBPyConnection) -> None:
    """`make coverage` - mart_detection_coverage on its own, since the tier/
    reachable/attempts columns are meaningful before any session has been
    triaged (recall by source is simply absent until orders exist)."""
    _print_detection_coverage(con)


def main() -> None:
    logging.basicConfig(level=os.environ.get("LOG_LEVEL", "INFO"))
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=["triage", "eval", "coverage"])
    parser.add_argument("--warehouse", type=Path, default=DEFAULT_WAREHOUSE)
    parser.add_argument("--limit", type=int, default=DEFAULT_LIMIT)
    parser.add_argument(
        "--stratified-per-villain",
        type=int,
        default=None,
        help=(
            "ignore the triage threshold; take up to N sessions from EACH "
            "villain instead. For evaluation breadth (docs/06 Phase 6 "
            "checkpoint: 30+ sessions across all twelve villains) - the "
            "threshold alone only ever reaches 7 of 12 (docs/02's "
            "calibration note). Not the production trigger."
        ),
    )
    parser.add_argument(
        "--snapshot",
        help="eval: the snapshot to report. Must be the one the evaluation tables were "
        "built for; `make eval SNAPSHOT=<id>` rebuilds them for another.",
    )
    parser.add_argument(
        "--allow-orphans",
        action="store_true",
        help="eval: warn, rather than fail, when orders have no fct_attack_runs row",
    )
    args = parser.parse_args()

    if not args.warehouse.exists():
        print(f"no warehouse at {args.warehouse} - run `make transform` first", file=sys.stderr)
        raise SystemExit(1)

    con = duckdb.connect(str(args.warehouse))
    con.execute("SET TimeZone = 'UTC'")
    try:
        if args.command == "triage":
            run_triage(con, args.limit, args.stratified_per_villain)
        elif args.command == "eval":
            run_eval(con, args.snapshot, args.allow_orphans)
        else:
            run_coverage(con)
    finally:
        con.close()


if __name__ == "__main__":
    main()
