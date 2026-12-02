import base64
from collections.abc import Iterator
from dataclasses import dataclass, field

from app.models import (
    ORGAN_CATALOG,
    ClosingMode,
    CongregationToolFeedback,
    HiddenCongregationSeed,
    OrganCue,
    PreacherMovementRecord,
    ServiceInput,
    ServiceOutcome,
    ServiceReveal,
    SessionTelemetry,
    TurnScore,
)

MAX_MOVEMENTS = 7
QUENCHED_THRESHOLD = 2
SHOUT_THRESHOLD = 9


@dataclass
class _ServiceState:
    subject: str
    mock_tts: bool
    seed: HiddenCongregationSeed
    heat_index: int
    telemetry: SessionTelemetry
    active_bed: str = "none"
    last_feedback: dict | None = None
    prior_movements: list[PreacherMovementRecord] = field(default_factory=list)
    turn_scores: list[TurnScore] = field(default_factory=list)


def compute_heat_index(current_heat: int, substance_score: int, resonance_score: int) -> int:
    avg = (substance_score + resonance_score) / 2
    if avg >= 4.5:
        delta = 2
    elif avg >= 3.5:
        delta = 1
    elif avg >= 2.5:
        delta = 0
    elif avg >= 1.5:
        delta = -1
    else:
        delta = -2
    if substance_score <= 2:
        delta = min(delta, 0)
    return max(1, min(10, current_heat + delta))


def resolve_organ_cue(requested_cue: str | None, active_bed: str) -> tuple[OrganCue, str, dict | None]:
    cleaned = (requested_cue or "").strip()
    if not cleaned or cleaned == "none":
        return "none", active_bed, None
    if cleaned in ORGAN_CATALOG:
        mode = ORGAN_CATALOG[cleaned]
        next_bed = cleaned if mode == "bed" else active_bed
        return cleaned, next_bed, {
            "cue": cleaned,
            "mode": mode,
            "src": f"/static/audio/{cleaned}.mp3",
            "active_bed": next_bed,
        }
    return "none", active_bed, {
        "cue": active_bed,
        "active_bed": active_bed,
        "error": f"Unknown organ cue {cleaned!r}; preserved current organ state ({active_bed}).",
    }


def _generate_preacher_step(
    state: _ServiceState, movement_num: int, closing_mode: ClosingMode, agent
) -> tuple[PreacherMovementRecord, str, dict | None]:
    raw_move, move_tokens, move_tool_calls = agent.generate_preacher_movement(
        state.subject, movement_num, state.prior_movements, state.last_feedback, closing_mode
    )
    state.telemetry.llm_tokens += move_tokens
    state.telemetry.tool_calls += move_tool_calls
    record_cue, next_bed, organ_event = resolve_organ_cue(raw_move.get("organ_cue"), state.active_bed)
    record = PreacherMovementRecord(
        movement=movement_num,
        vocal_direction=raw_move.get("vocal_direction", ""),
        spoken_text=raw_move.get("spoken_text", ""),
        organ_cue=record_cue,
        closing_mode=closing_mode,
    )
    return record, next_bed, organ_event


def _evaluate_congregation_step(
    state: _ServiceState, movement_num: int, record: PreacherMovementRecord, agent
) -> tuple[CongregationToolFeedback, int]:
    raw_fb, eval_tokens, tool_calls = agent.evaluate_movement(
        state.subject, state.seed, movement_num, record, state.heat_index
    )
    state.telemetry.llm_tokens += eval_tokens
    state.telemetry.tool_calls += tool_calls
    feedback = CongregationToolFeedback.model_validate(
        {**raw_fb, "movement": movement_num, "heat_index": state.heat_index}
    )
    next_heat = compute_heat_index(state.heat_index, feedback.substance_score, feedback.resonance_score)
    return feedback, next_heat


def _check_breaker(heat_index: int) -> tuple[ServiceOutcome, ClosingMode] | None:
    if heat_index <= QUENCHED_THRESHOLD:
        return "quenched", "benediction"
    if heat_index >= SHOUT_THRESHOLD:
        return "shout", "shout_climax"
    return None


def _build_reveal_step(state: _ServiceState, outcome: ServiceOutcome, agent) -> ServiceReveal:
    raw_summary, summary_tokens = agent.generate_closing_summary(
        state.subject, state.seed, outcome, state.turn_scores
    )
    state.telemetry.llm_tokens += summary_tokens
    return ServiceReveal.model_validate(
        {
            "outcome": outcome,
            "mood": state.seed.mood,
            "secret_reason": state.seed.secret_reason,
            "turn_scores": state.turn_scores,
            **raw_summary,
        }
    )


def _attach_speech_audio(
    payload: dict, text: str, voice: str, vocal_direction: str, state: _ServiceState, agent
) -> dict:
    if state.mock_tts:
        return payload
    try:
        wav_bytes, audio_tokens = agent.synthesize_speech(text, voice, vocal_direction)
        if not wav_bytes:
            raise RuntimeError("Empty WAV audio returned.")
    except Exception as exc:
        return {**payload, "audio_error": f"Voice synthesis failed ({voice}): {exc}"}
    state.telemetry.tts_audio_tokens += audio_tokens
    return {**payload, "audio_wav_b64": base64.b64encode(wav_bytes).decode("ascii")}


def _emit_preacher_movement(
    state: _ServiceState, movement_num: int, closing_mode: ClosingMode, agent
):
    try:
        record, next_bed, organ_event = _generate_preacher_step(state, movement_num, closing_mode, agent)
    except Exception as exc:
        yield ("error", {"message": f"Preacher movement {movement_num} failed: {exc}"})
        return None
    state.active_bed = next_bed
    if organ_event is not None:
        yield ("organ_cue", {"movement": movement_num, **organ_event})
    move_payload = _attach_speech_audio(
        record.model_dump(), record.spoken_text, "preacher", record.vocal_direction, state, agent
    )
    yield ("preacher_movement", move_payload)
    yield ("telemetry_update", state.telemetry.model_dump())
    return record


def _emit_congregation_feedback(
    state: _ServiceState, movement_num: int, record: PreacherMovementRecord, agent
):
    try:
        feedback, next_heat = _evaluate_congregation_step(state, movement_num, record, agent)
    except Exception as exc:
        yield ("error", {"message": f"Invalid Congregation feedback on movement {movement_num}: {exc}"})
        return False
    observable = {"implicit_cues": list(feedback.implicit_cues), "explicit_call": feedback.explicit_call}
    state.last_feedback = observable
    state.heat_index = next_heat
    state.turn_scores.append(
        TurnScore(
            movement=movement_num,
            substance=feedback.substance_score,
            resonance=feedback.resonance_score,
            heat_index=next_heat,
        )
    )
    fb_payload = {"movement": movement_num, **observable, "callout_voice": feedback.callout_voice, "heat_index": next_heat}
    if feedback.explicit_call and feedback.callout_voice:
        fb_payload = _attach_speech_audio(
            fb_payload, feedback.explicit_call, feedback.callout_voice, "", state, agent
        )
    yield ("congregation_feedback", fb_payload)
    yield ("telemetry_update", state.telemetry.model_dump())
    return True


def _run_regular_turns(state: _ServiceState, agent):
    for movement_num in range(1, MAX_MOVEMENTS + 1):
        turn_closing: ClosingMode = "final_movement" if movement_num == MAX_MOVEMENTS else "none"
        record = yield from _emit_preacher_movement(state, movement_num, turn_closing, agent)
        if record is None:
            return None
        state.prior_movements.append(record)
        ok = yield from _emit_congregation_feedback(state, movement_num, record, agent)
        if not ok:
            return None
        if breaker := _check_breaker(state.heat_index):
            return breaker[0], breaker[1], movement_num
    return "completed", None, MAX_MOVEMENTS


def _finish_service(
    state: _ServiceState,
    outcome: ServiceOutcome,
    closing_mode: ClosingMode | None,
    last_movement: int,
    agent,
) -> Iterator[tuple[str, dict]]:
    if closing_mode is not None:
        if outcome == "shout":
            yield (
                "shout_triggered",
                {"movement": last_movement, "heat_index": state.heat_index, "cue": "shout", "src": "/static/audio/shout.mp3"},
            )
        closing_num = min(last_movement + 1, MAX_MOVEMENTS)
        record = yield from _emit_preacher_movement(state, closing_num, closing_mode, agent)
        if record is None:
            return

    try:
        reveal = _build_reveal_step(state, outcome, agent)
    except Exception as exc:
        yield ("error", {"message": f"Invalid closing reveal: {exc}"})
        return
    yield ("telemetry_update", state.telemetry.model_dump())
    yield ("service_reveal", reveal.model_dump())
    yield ("service_ended", {"outcome": outcome})


def run_service(service_input: ServiceInput, agent) -> Iterator[tuple[str, dict]]:
    telemetry = SessionTelemetry()
    try:
        raw_seed, seed_tokens = agent.generate_seed(service_input.subject)
        telemetry.llm_tokens += seed_tokens
        seed = HiddenCongregationSeed.model_validate(raw_seed)
    except Exception as exc:
        yield ("error", {"message": f"Invalid initial congregation state: {exc}"})
        return

    yield (
        "service_started",
        {"subject": service_input.subject, "mock_tts": service_input.mock_tts, "heat_index": seed.starting_heat},
    )
    state = _ServiceState(
        subject=service_input.subject,
        mock_tts=service_input.mock_tts,
        seed=seed,
        heat_index=seed.starting_heat,
        telemetry=telemetry,
    )
    turn_result = yield from _run_regular_turns(state, agent)
    if turn_result is None:
        return
    outcome, closing_mode, last_movement = turn_result
    yield from _finish_service(state, outcome, closing_mode, last_movement, agent)
