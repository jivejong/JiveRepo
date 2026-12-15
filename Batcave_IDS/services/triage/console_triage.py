"""Single-session triage path for a console session's finale (Phase 10),
bypassing the production threshold selector (`_select_sessions`,
`services/triage/__main__.py`) on purpose: no console session can ever
clear it. The threshold was calibrated against `BehaviorProfile`-paced
traffic; human pacing produces a structurally lower `threat_score` -
every console session observed so far scores 10.5-50.2 against a
threshold of 60 (docs/08). This bypass reads as "every console playthrough
deserves a finale regardless of score," not a general loosening of triage
eligibility - it refuses outright on a non-console session rather than
silently triaging one, so nothing here can change what bare `make triage`
selects.

The per-session steps (`write_session_baseline`, `write_session_llm`) are
here and `run_triage()` (`services/triage/__main__.py`) calls the same ones, so
the console's one-off case cannot drift from what every other session gets.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from typing import NamedTuple

import duckdb
from google import genai

from services.triage.baseline import (
    classify_techniques,
    classify_villain,
    load_reference_profiles,
    villain_archetype_map,
)
from services.triage.context import FEATURE_COLUMNS, build_session_context
from services.triage.llm import TriageResult, resolve_villain_slug, triage_session
from services.triage.prompt import PROMPT_VERSION, build_system_prompt
from services.triage.store import (
    CONSOLE_SNAPSHOT_ID,
    ensure_table,
    technique_id_to_attack_id,
    write_baseline_order,
    write_llm_order,
)


@dataclass(frozen=True)
class ConsoleTriagePrediction:
    """What the finale needs to render the counterstrike readout - the
    prediction actually used to attribute it, whichever source produced it
    (docs/08: "the suspect comes from the model, not from ground truth")."""

    source: str  # 'llm' or 'baseline'
    suspected_villain: str | None
    confidence: float | None
    identified_attack_ids: list[str]
    llm_error: str | None = None  # why an LLM that was asked gave no usable answer


class NotAConsoleSessionError(ValueError):
    """Raised when the bypass is asked to triage a session that either
    doesn't exist yet in fct_attack_runs (the caller's dbt build hasn't
    landed it) or exists but isn't session_source='console' - refusing is
    the point, not an edge case to tolerate silently."""


def _feature_dict(con: duckdb.DuckDBPyConnection, session_id: str) -> dict:
    row = con.execute(
        f"select {', '.join(FEATURE_COLUMNS)} from int_session_features_observed "
        "where session_id = ?",
        [session_id],
    ).fetchone()
    return dict(zip(FEATURE_COLUMNS, row, strict=True))


class LlmInputs(NamedTuple):
    """What every LLM order in one run shares."""

    system_prompt: str
    known_villains: set[str]
    known_attack_ids: set[str]


def load_llm_inputs(con: duckdb.DuckDBPyConnection) -> LlmInputs:
    return LlmInputs(
        system_prompt=build_system_prompt(con),
        known_villains={
            r[0] for r in con.execute("select villain_slug from dim_villains").fetchall()
        },
        known_attack_ids={
            r[0] for r in con.execute("select attack_id from dim_techniques").fetchall()
        },
    )


def write_session_baseline(
    con: duckdb.DuckDBPyConnection,
    session_id: str,
    run_id: str,
    *,
    profiles: dict,
    id_map: dict[str, str],
    archetypes: dict[str, str],
    snapshot_id: str,
) -> tuple[str, float, list[dict]]:
    """Classify one session by rule and write its baseline order. Returns the
    suspect, the confidence and the technique predictions."""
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
    return predicted, confidence, techniques


def write_session_llm(
    con: duckdb.DuckDBPyConnection,
    session_id: str,
    run_id: str,
    *,
    llm_client: genai.Client,
    inputs: LlmInputs,
    snapshot_id: str,
) -> TriageResult:
    """Ask the LLM about one session and write its order."""
    context = build_session_context(con, session_id)
    result = triage_session(
        llm_client,
        inputs.system_prompt,
        context,
        inputs.known_villains,
        inputs.known_attack_ids,
        prompt_version=PROMPT_VERSION,
    )
    write_llm_order(con, session_id, run_id, result, snapshot_id=snapshot_id)
    return result


def _console_run_id(con: duckdb.DuckDBPyConnection, session_id: str) -> str:
    """The session's run_id; refuses anything but a landed console session."""
    row = con.execute(
        "select session_source, run_id from fct_attack_runs where session_id = ?",
        [session_id],
    ).fetchone()
    if row is None:
        raise NotAConsoleSessionError(
            f"session_id={session_id!r} has no fct_attack_runs row yet - run dbt build first"
        )
    session_source, run_id = row
    if session_source != "console":
        raise NotAConsoleSessionError(
            f"session_id={session_id!r} is session_source={session_source!r}, "
            "not 'console' - the threshold bypass is scoped to console "
            "sessions only and refuses everything else on purpose"
        )
    return run_id


def triage_console_session(
    con: duckdb.DuckDBPyConnection,
    session_id: str,
    llm_client: genai.Client | None,
) -> ConsoleTriagePrediction:
    """Triages exactly one session, bypassing the threshold. Always writes
    the baseline order; additionally calls the LLM and writes its order
    when `llm_client` is not None (the same zero-credential contract
    `run_triage` applies - docs/04's Configuration section). Returns the
    prediction the finale should attribute from: the LLM's when it ran,
    the baseline's otherwise - the same precedence docs/04 documents for
    "without GEMINI_API_KEY, triage runs the baseline instead"."""
    run_id = _console_run_id(con, session_id)

    ensure_table(con)
    id_map = technique_id_to_attack_id(con)
    predicted, confidence, techniques = write_session_baseline(
        con,
        session_id,
        run_id,
        profiles=load_reference_profiles(),
        id_map=id_map,
        archetypes=villain_archetype_map(con),
        snapshot_id=CONSOLE_SNAPSHOT_ID,
    )
    result = ConsoleTriagePrediction(
        source="baseline",
        suspected_villain=predicted,
        confidence=confidence,
        identified_attack_ids=[
            id_map.get(t["technique_id"], t["technique_id"]) for t in techniques
        ],
    )

    if llm_client is not None:
        inputs = load_llm_inputs(con)
        llm_result = write_session_llm(
            con,
            session_id,
            run_id,
            llm_client=llm_client,
            inputs=inputs,
            snapshot_id=CONSOLE_SNAPSHOT_ID,
        )
        if not llm_result.parse_failed:
            parsed = llm_result.parsed or {}
            result = ConsoleTriagePrediction(
                source="llm",
                suspected_villain=resolve_villain_slug(
                    parsed.get("suspected_villain"), inputs.known_villains
                ),
                confidence=parsed.get("confidence"),
                identified_attack_ids=[
                    t.get("attack_id")
                    for t in parsed.get("identified_techniques", [])
                    if isinstance(t, dict) and t.get("attack_id")
                ],
            )
        else:
            result = replace(result, llm_error=llm_result.error)

    con.commit()
    return result
