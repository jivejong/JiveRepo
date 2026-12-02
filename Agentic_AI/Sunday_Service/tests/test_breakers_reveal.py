import pytest

from app.models import ServiceInput
from app.orchestrator import run_service


class _BreakerAdapter:
    def __init__(self, starting_heat: int, scores: list[tuple[int, int]], summary_override: dict | None = None) -> None:
        self.starting_heat = starting_heat
        self.scores = scores
        self.summary_override = summary_override

    def generate_seed(self, subject: str) -> tuple[dict, int]:
        return {"mood": "weary", "secret_reason": "Long season of loss.", "starting_heat": self.starting_heat}, 10

    def generate_preacher_movement(self, subject, movement, prior_movements, last_feedback, closing_mode):
        return {"vocal_direction": "Earnest", "spoken_text": f"Movement {movement} ({closing_mode}) on {subject}."}, 20, 0

    def evaluate_movement(self, subject, seed, movement, preacher_movement, current_heat):
        substance, resonance = self.scores[movement - 1] if movement - 1 < len(self.scores) else (3, 3)
        return {
            "implicit_cues": ["NODDING_SLOWLY"],
            "substance_score": substance,
            "resonance_score": resonance,
            "internal_thought": "Noted.",
        }, 15, 1

    def generate_closing_summary(self, subject, seed, outcome, turn_scores):
        if self.summary_override is not None:
            return self.summary_override, 10
        return {"summary": f"Concluded with {outcome}."}, 10


@pytest.mark.parametrize("starting_heat,scores,expected_heat", [(3, [(1, 2)], 2), (3, [(1, 1)], 1)])
def test_r006_low_heat_triggers_quenched_benediction_and_halts_turns(
    starting_heat: int, scores: list[tuple[int, int]], expected_heat: int
) -> None:
    events = list(run_service(ServiceInput(subject="Grace", mock_tts=True), _BreakerAdapter(starting_heat, scores)))
    preacher = [p for name, p in events if name == "preacher_movement"]
    reveal = dict(events)["service_reveal"]
    assert [p["closing_mode"] for p in preacher] == ["none", "benediction"]
    assert sum(1 for name, _ in events if name == "congregation_feedback") == 1
    assert not any(name == "shout_triggered" for name, _ in events)
    assert reveal["outcome"] == "quenched" and reveal["turn_scores"][0]["heat_index"] == expected_heat
    assert reveal["mood"] == "weary" and reveal["secret_reason"] == "Long season of loss." and reveal["summary"]
    assert events[-1] == ("service_ended", {"outcome": "quenched"})


def test_r006_r007_r012_mid_heat_completes_normally_with_reveal() -> None:
    events = list(run_service(ServiceInput(subject="Grace", mock_tts=True), _BreakerAdapter(5, [])))
    preacher = [p for name, p in events if name == "preacher_movement"]
    reveal = dict(events)["service_reveal"]
    assert [p["closing_mode"] for p in preacher] == ["none"] * 6 + ["final_movement"]
    assert not any(name == "shout_triggered" for name, _ in events)
    assert reveal["outcome"] == "completed" and len(reveal["turn_scores"]) == 7
    assert reveal["mood"] == "weary" and reveal["secret_reason"] == "Long season of loss." and reveal["summary"]
    assert events[-1] == ("service_ended", {"outcome": "completed"})


@pytest.mark.parametrize("starting_heat,scores,expected_turns,expected_heat", [
    (7, [(5, 5)], 1, 9),
    (6, [(5, 5), (5, 5)], 2, 10),
])
def test_r007_r012_high_heat_triggers_shout_climax_and_reveal(
    starting_heat: int, scores: list[tuple[int, int]], expected_turns: int, expected_heat: int
) -> None:
    events = list(run_service(ServiceInput(subject="Grace", mock_tts=True), _BreakerAdapter(starting_heat, scores)))
    preacher = [p for name, p in events if name == "preacher_movement"]
    reveal = dict(events)["service_reveal"]
    shout = dict(events)["shout_triggered"]
    assert shout["movement"] == expected_turns and shout["heat_index"] == expected_heat
    assert [p["closing_mode"] for p in preacher] == ["none"] * expected_turns + ["shout_climax"]
    assert sum(1 for name, _ in events if name == "congregation_feedback") == expected_turns
    assert reveal["outcome"] == "shout" and reveal["turn_scores"][-1]["heat_index"] == expected_heat
    assert events[-1] == ("service_ended", {"outcome": "shout"})


@pytest.mark.parametrize("bad_summary", [{}, {"summary": "   "}, {"summary": "ok", "secret_reason": ""}, {"summary": "ok", "outcome": "unknown"}])
def test_r012_incomplete_reveal_payload_emits_error(bad_summary: dict) -> None:
    adapter = _BreakerAdapter(5, [], summary_override=bad_summary)
    events = list(run_service(ServiceInput(subject="Grace", mock_tts=True), adapter))
    names = [name for name, _ in events]
    assert "error" in names
    assert "service_reveal" not in names and "service_ended" not in names
