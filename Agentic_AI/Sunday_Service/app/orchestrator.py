import base64
from collections.abc import Iterator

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
    subject: str,
    movement_num: int,
    prior_movements: list[PreacherMovementRecord],
    last_feedback: dict | None,
    closing_mode: ClosingMode,
    active_bed: str,
    telemetry: SessionTelemetry,
    agent,
) -> tuple[PreacherMovementRecord, str, dict | None]:
    raw_move, move_tokens, move_tool_calls = agent.generate_preacher_movement(
        subject, movement_num, prior_movements, last_feedback, closing_mode
    )
    telemetry.llm_tokens += move_tokens
    telemetry.tool_calls += move_tool_calls
    record_cue, next_bed, organ_event = resolve_organ_cue(raw_move.get("organ_cue"), active_bed)
    record = PreacherMovementRecord(
        movement=movement_num,
        vocal_direction=raw_move.get("vocal_direction", ""),
        spoken_text=raw_move.get("spoken_text", ""),
        organ_cue=record_cue,
        closing_mode=closing_mode,
    )
    return record, next_bed, organ_event


def _evaluate_congregation_step(
    subject: str,
    seed: HiddenCongregationSeed,
    movement_num: int,
    record: PreacherMovementRecord,
    heat_index: int,
    telemetry: SessionTelemetry,
    agent,
) -> tuple[CongregationToolFeedback, int]:
    raw_fb, eval_tokens, tool_calls = agent.evaluate_movement(
        subject, seed, movement_num, record, heat_index
    )
    telemetry.llm_tokens += eval_tokens
    telemetry.tool_calls += tool_calls
    feedback = CongregationToolFeedback.model_validate(
        {**raw_fb, "movement": movement_num, "heat_index": heat_index}
    )
    next_heat = compute_heat_index(heat_index, feedback.substance_score, feedback.resonance_score)
    return feedback, next_heat


def _check_breaker(heat_index: int) -> tuple[ServiceOutcome, ClosingMode] | None:
    if heat_index <= QUENCHED_THRESHOLD:
        return "quenched", "benediction"
    if heat_index >= SHOUT_THRESHOLD:
        return "shout", "shout_climax"
    return None


def _build_reveal_step(
    subject: str,
    seed: HiddenCongregationSeed,
    outcome: ServiceOutcome,
    turn_scores: list[TurnScore],
    telemetry: SessionTelemetry,
    agent,
) -> ServiceReveal:
    raw_summary, summary_tokens = agent.generate_closing_summary(subject, seed, outcome, turn_scores)
    telemetry.llm_tokens += summary_tokens
    return ServiceReveal.model_validate(
        {
            "outcome": outcome,
            "mood": seed.mood,
            "secret_reason": seed.secret_reason,
            "turn_scores": turn_scores,
            **raw_summary,
        }
    )


def _attach_speech_audio(
    payload: dict,
    text: str,
    voice: str,
    vocal_direction: str,
    mock_tts: bool,
    telemetry: SessionTelemetry,
    agent,
) -> dict:
    if mock_tts:
        return payload
    try:
        wav_bytes, audio_tokens = agent.synthesize_speech(text, voice, vocal_direction)
        if not wav_bytes:
            raise RuntimeError("Empty WAV audio returned.")
    except Exception as exc:
        return {**payload, "audio_error": f"Voice synthesis failed ({voice}): {exc}"}
    telemetry.tts_audio_tokens += audio_tokens
    return {**payload, "audio_wav_b64": base64.b64encode(wav_bytes).decode("ascii")}


def _emit_preacher_movement(
    subject: str,
    movement_num: int,
    prior_movements: list[PreacherMovementRecord],
    last_feedback: dict | None,
    closing_mode: ClosingMode,
    active_bed: str,
    mock_tts: bool,
    telemetry: SessionTelemetry,
    agent,
):
    try:
        record, next_bed, organ_event = _generate_preacher_step(
            subject, movement_num, prior_movements, last_feedback, closing_mode, active_bed, telemetry, agent
        )
    except Exception as exc:
        yield ("error", {"message": f"Preacher movement {movement_num} failed: {exc}"})
        return None
    if organ_event is not None:
        yield ("organ_cue", {"movement": movement_num, **organ_event})
    move_payload = _attach_speech_audio(
        record.model_dump(), record.spoken_text, "preacher", record.vocal_direction, mock_tts, telemetry, agent
    )
    yield ("preacher_movement", move_payload)
    yield ("telemetry_update", telemetry.model_dump())
    return record, next_bed


def _emit_congregation_feedback(
    subject: str,
    seed: HiddenCongregationSeed,
    movement_num: int,
    record: PreacherMovementRecord,
    heat_index: int,
    mock_tts: bool,
    turn_scores: list[TurnScore],
    telemetry: SessionTelemetry,
    agent,
):
    try:
        feedback, next_heat = _evaluate_congregation_step(
            subject, seed, movement_num, record, heat_index, telemetry, agent
        )
    except Exception as exc:
        yield ("error", {"message": f"Invalid Congregation feedback on movement {movement_num}: {exc}"})
        return None
    observable = {"implicit_cues": list(feedback.implicit_cues), "explicit_call": feedback.explicit_call}
    turn_scores.append(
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
            fb_payload, feedback.explicit_call, feedback.callout_voice, "", mock_tts, telemetry, agent
        )
    yield ("congregation_feedback", fb_payload)
    yield ("telemetry_update", telemetry.model_dump())
    return observable, next_heat


def _run_regular_turns(
    subject: str,
    seed: HiddenCongregationSeed,
    heat_index: int,
    mock_tts: bool,
    prior_movements: list[PreacherMovementRecord],
    turn_scores: list[TurnScore],
    telemetry: SessionTelemetry,
    agent,
):
    last_feedback: dict | None = None
    active_bed = "none"
    for movement_num in range(1, MAX_MOVEMENTS + 1):
        turn_closing: ClosingMode = "final_movement" if movement_num == MAX_MOVEMENTS else "none"
        emitted = yield from _emit_preacher_movement(
            subject, movement_num, prior_movements, last_feedback, turn_closing, active_bed, mock_tts, telemetry, agent
        )
        if emitted is None:
            return None
        record, active_bed = emitted
        prior_movements.append(record)
        evaluated = yield from _emit_congregation_feedback(
            subject, seed, movement_num, record, heat_index, mock_tts, turn_scores, telemetry, agent
        )
        if evaluated is None:
            return None
        last_feedback, heat_index = evaluated
        if breaker := _check_breaker(heat_index):
            return breaker[0], breaker[1], movement_num, heat_index, last_feedback, active_bed
    return "completed", None, MAX_MOVEMENTS, heat_index, last_feedback, active_bed


def _finish_service(
    subject: str,
    seed: HiddenCongregationSeed,
    outcome: ServiceOutcome,
    closing_mode: ClosingMode | None,
    last_movement: int,
    heat_index: int,
    mock_tts: bool,
    prior_movements: list[PreacherMovementRecord],
    last_feedback: dict | None,
    active_bed: str,
    turn_scores: list[TurnScore],
    telemetry: SessionTelemetry,
    agent,
) -> Iterator[tuple[str, dict]]:
    if closing_mode is not None:
        if outcome == "shout":
            yield (
                "shout_triggered",
                {"movement": last_movement, "heat_index": heat_index, "cue": "shout", "src": "/static/audio/shout.mp3"},
            )
        closing_num = min(last_movement + 1, MAX_MOVEMENTS)
        emitted = yield from _emit_preacher_movement(
            subject, closing_num, prior_movements, last_feedback, closing_mode, active_bed, mock_tts, telemetry, agent
        )
        if emitted is None:
            return

    try:
        reveal = _build_reveal_step(subject, seed, outcome, turn_scores, telemetry, agent)
    except Exception as exc:
        yield ("error", {"message": f"Invalid closing reveal: {exc}"})
        return
    yield ("telemetry_update", telemetry.model_dump())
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
    prior_movements: list[PreacherMovementRecord] = []
    turn_scores: list[TurnScore] = []
    turn_result = yield from _run_regular_turns(
        service_input.subject,
        seed,
        seed.starting_heat,
        service_input.mock_tts,
        prior_movements,
        turn_scores,
        telemetry,
        agent,
    )
    if turn_result is None:
        return
    outcome, closing_mode, last_movement, heat_index, last_feedback, active_bed = turn_result
    yield from _finish_service(
        service_input.subject,
        seed,
        outcome,
        closing_mode,
        last_movement,
        heat_index,
        service_input.mock_tts,
        prior_movements,
        last_feedback,
        active_bed,
        turn_scores,
        telemetry,
        agent,
    )
