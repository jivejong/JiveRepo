"""Writes triage predictions (LLM or baseline) into the warehouse as a plain
table dbt reads as a source - the bridge between Python (which has to call
Gemini / run the baseline classifier) and the SQL evaluation layer.

`raw_triage_predictions` is deliberately NOT a dbt model: dbt can't call an
external API or run Python classification logic, so this table is the one
place in the warehouse written directly rather than derived by `dbt run`.
`fct_intervention_orders` (Phase 6) declares it as a dbt `source` and builds
on top of it like any other landed data.

Both the LLM and the baseline write into the SAME table with a `source`
discriminator column (`llm` / `baseline`), same shape, so the evaluation
marts score them side by side without a schema fork - the whole point of
"run it on every session alongside the LLM, report both side by side"
(docs/04).

Technique predictions are normalized to `attack_id` before writing, even
though the baseline computes `technique_id` internally: the LLM only ever
speaks `attack_id` (docs/04's output contract), and ground truth
(`stg_attack_attempts`) is joined via `dim_techniques` either way, so
`attack_id` is the one common key both prediction sources can be compared on.

Every row carries a `snapshot_id`, one per triage run, and it is part of the
order's key. A new run adds rows beside the earlier ones, and the evaluation
marts read exactly one snapshot (transform/models/marts/int_eval_snapshot.sql).
"""

from __future__ import annotations

import json
from datetime import UTC, datetime
from typing import Any

import duckdb

TABLE_NAME = "raw_triage_predictions"

# The console finale's predictions share one snapshot, which is never the
# default for evaluation. Rows written before snapshots existed are 'legacy'.
CONSOLE_SNAPSHOT_ID = "console"
LEGACY_SNAPSHOT_ID = "legacy"

_SCHEMA = """
create table if not exists raw_triage_predictions (
    order_id varchar primary key,
    session_id varchar,
    run_id varchar,
    source varchar,                  -- 'llm' or 'baseline'
    prompt_version varchar,
    model_name varchar,
    issued_at timestamp,
    threat_level varchar,
    suspected_villain varchar,
    alternate_suspects varchar,      -- JSON array
    suspected_archetype varchar,
    confidence double,
    identified_techniques varchar,   -- JSON array of {attack_id, confidence, evidence}
    identified_tactics varchar,      -- JSON array
    reconstructed_stage_reached integer,
    reasoning varchar,
    in_person_intervention_required boolean,
    recommended_countermeasures varchar,  -- JSON array
    attack_pattern_summary varchar,
    parse_failed boolean,
    hallucinated_villain boolean,
    hallucinated_technique_count integer,
    latency_ms double,
    input_tokens integer,
    output_tokens integer,
    snapshot_id varchar
)
"""


def ensure_table(con: duckdb.DuckDBPyConnection) -> None:
    """Creates the table, and brings one made before snapshots up to date."""
    con.execute(_SCHEMA)
    con.execute(f"alter table {TABLE_NAME} add column if not exists snapshot_id varchar")
    con.execute(
        f"update {TABLE_NAME} set snapshot_id = ? where snapshot_id is null",
        [LEGACY_SNAPSHOT_ID],
    )


def new_snapshot_id(kind: str) -> str:
    """One id per triage run, e.g. 20261212T184500Z-strat3."""
    return f"{datetime.now(UTC):%Y%m%dT%H%M%SZ}-{kind}"


def _order_id(snapshot_id: str, session_id: str, source: str) -> str:
    # Deterministic, not random: the same session and source written twice into
    # one snapshot overwrites. Another snapshot gets its own row.
    return f"{snapshot_id}:{session_id}:{source}"


def _write(con: duckdb.DuckDBPyConnection, row: dict[str, Any]) -> None:
    """Replaces the row with this order_id. Columns are named, so a column added
    to the table later can't shift these values into the wrong ones."""
    ensure_table(con)
    con.execute(f"delete from {TABLE_NAME} where order_id = ?", [row["order_id"]])
    con.execute(
        f"insert into {TABLE_NAME} ({', '.join(row)}) values ({', '.join('?' * len(row))})",
        list(row.values()),
    )


def technique_id_to_attack_id(con: duckdb.DuckDBPyConnection) -> dict[str, str]:
    return dict(con.execute("select technique_id, attack_id from dim_techniques").fetchall())


def write_llm_order(
    con: duckdb.DuckDBPyConnection,
    session_id: str,
    run_id: str,
    result: Any,  # services.triage.llm.TriageResult
    *,
    snapshot_id: str,
) -> None:
    """Writes one LLM prediction. A parse_failed result still gets a row -
    docs/04's evaluation marts need to see the failure rate, not just the
    successes."""
    parsed = result.parsed or {}
    _write(
        con,
        {
            "order_id": _order_id(snapshot_id, session_id, "llm"),
            "snapshot_id": snapshot_id,
            "session_id": session_id,
            "run_id": run_id,
            "source": "llm",
            "prompt_version": result.prompt_version,
            "model_name": result.model_name,
            "issued_at": datetime.now(UTC),
            "threat_level": parsed.get("threat_level"),
            "suspected_villain": parsed.get("suspected_villain"),
            "alternate_suspects": json.dumps(parsed.get("alternate_suspects", [])),
            "suspected_archetype": parsed.get("suspected_archetype"),
            "confidence": parsed.get("confidence"),
            "identified_techniques": json.dumps(parsed.get("identified_techniques", [])),
            "identified_tactics": json.dumps(parsed.get("identified_tactics", [])),
            "reconstructed_stage_reached": parsed.get("reconstructed_stage_reached"),
            "reasoning": parsed.get("reasoning"),
            "in_person_intervention_required": parsed.get("in_person_intervention_required"),
            "recommended_countermeasures": json.dumps(
                parsed.get("recommended_countermeasures", [])
            ),
            "attack_pattern_summary": parsed.get("attack_pattern_summary"),
            "parse_failed": result.parse_failed,
            "hallucinated_villain": result.hallucinated_villain,
            "hallucinated_technique_count": result.hallucinated_technique_count,
            "latency_ms": result.latency_ms,
            "input_tokens": result.input_tokens,
            "output_tokens": result.output_tokens,
        },
    )


def write_baseline_order(
    con: duckdb.DuckDBPyConnection,
    session_id: str,
    run_id: str,
    *,
    snapshot_id: str,
    suspected_villain: str,
    alternate_suspects: list[str],
    confidence: float,
    technique_predictions: list[dict],
    id_map: dict[str, str],
    archetype: str | None = None,
) -> None:
    """Writes one baseline prediction in the same shape an LLM order takes,
    so both score through the same evaluation marts. `threat_level` and the
    prose fields (reasoning, countermeasures, summary) are structurally
    absent - the baseline doesn't generate prose, only classifications, and
    those columns stay null rather than being filled with a placeholder."""
    attack_ids = [
        {
            "attack_id": id_map.get(p["technique_id"], p["technique_id"]),
            "confidence": 1.0,
            "evidence": f"{p['evidence_feature']}={p['evidence_count']}",
        }
        for p in technique_predictions
    ]
    _write(
        con,
        {
            "order_id": _order_id(snapshot_id, session_id, "baseline"),
            "snapshot_id": snapshot_id,
            "session_id": session_id,
            "run_id": run_id,
            "source": "baseline",
            "prompt_version": "rule-based-v2",
            "model_name": "nearest-centroid+keyword",
            "issued_at": datetime.now(UTC),
            "suspected_villain": suspected_villain,
            "alternate_suspects": json.dumps(alternate_suspects),
            "suspected_archetype": archetype,
            "confidence": confidence,
            "identified_techniques": json.dumps(attack_ids),
            "identified_tactics": "[]",
            "recommended_countermeasures": "[]",
            "parse_failed": False,
            "hallucinated_villain": False,
            "hallucinated_technique_count": 0,
        },
    )
