from collections.abc import Iterator

from app.models import (
    ClosingMode,
    CongregationToolFeedback,
    HiddenCongregationSeed,
    PreacherMovementRecord,
    ServiceInput,
    SessionTelemetry,
)

MAX_MOVEMENTS = 7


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


def _generate_preacher_step(
    subject: str,
    movement_num: int,
    prior_movements: list[PreacherMovementRecord],
    last_feedback: dict | None,
    telemetry: SessionTelemetry,
    agent,
) -> PreacherMovementRecord:
    closing_mode: ClosingMode = "final_movement" if movement_num == MAX_MOVEMENTS else "none"
    raw_move, move_tokens = agent.generate_preacher_movement(
        subject, movement_num, prior_movements, last_feedback, closing_mode
    )
    telemetry.llm_tokens += move_tokens
    return PreacherMovementRecord(
        movement=movement_num,
        vocal_direction=raw_move.get("vocal_direction", ""),
        spoken_text=raw_move.get("spoken_text", ""),
        organ_cue="none",
        closing_mode=closing_mode,
    )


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


def run_service(service_input: ServiceInput, agent) -> Iterator[tuple[str, dict]]:
    telemetry = SessionTelemetry()
    try:
        raw_seed, seed_tokens = agent.generate_seed(service_input.subject)
        telemetry.llm_tokens += seed_tokens
        seed = HiddenCongregationSeed.model_validate(raw_seed)
    except Exception as exc:
        yield ("error", {"message": f"Invalid initial congregation state: {exc}"})
        return

    heat_index = seed.starting_heat
    yield (
        "service_started",
        {"subject": service_input.subject, "mock_tts": service_input.mock_tts, "heat_index": heat_index},
    )

    prior_movements: list[PreacherMovementRecord] = []
    last_feedback: dict | None = None
    for movement_num in range(1, MAX_MOVEMENTS + 1):
        try:
            record = _generate_preacher_step(
                service_input.subject, movement_num, prior_movements, last_feedback, telemetry, agent
            )
        except Exception as exc:
            yield ("error", {"message": f"Preacher movement {movement_num} failed: {exc}"})
            return

        prior_movements.append(record)
        yield ("preacher_movement", record.model_dump())

        try:
            feedback, heat_index = _evaluate_congregation_step(
                service_input.subject, seed, movement_num, record, heat_index, telemetry, agent
            )
        except Exception as exc:
            yield ("error", {"message": f"Invalid Congregation feedback on movement {movement_num}: {exc}"})
            return

        last_feedback = {
            "implicit_cues": list(feedback.implicit_cues),
            "explicit_call": feedback.explicit_call,
        }
        yield (
            "congregation_feedback",
            {
                "movement": movement_num,
                "implicit_cues": last_feedback["implicit_cues"],
                "explicit_call": last_feedback["explicit_call"],
                "callout_voice": feedback.callout_voice,
                "heat_index": heat_index,
            },
        )
        yield ("telemetry_update", telemetry.model_dump())

    yield ("service_ended", {"outcome": "completed"})
