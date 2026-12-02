import pytest

from app.models import ServiceInput
from app.orchestrator import compute_heat_index, run_service


class _RecordingGeminiAdapter:
    def __init__(self, seed: dict, feedbacks: list[dict] | None = None) -> None:
        self.seed = seed
        self.feedbacks = feedbacks or []
        self.preacher_calls: list[dict] = []

    def generate_seed(self, subject: str) -> tuple[dict, int]:
        return self.seed, 10

    def generate_preacher_movement(self, subject, movement, prior_movements, last_feedback, closing_mode):
        self.preacher_calls.append({"movement": movement, "last_feedback": last_feedback, "closing_mode": closing_mode})
        return {"vocal_direction": "Steady", "spoken_text": f"Sermon movement {movement} on {subject}."}, 20, 0

    def evaluate_movement(self, subject, seed, movement, preacher_movement, current_heat):
        fb = self.feedbacks[movement - 1] if movement - 1 < len(self.feedbacks) else {
            "implicit_cues": ["NODDING_SLOWLY"],
            "substance_score": 3,
            "resonance_score": 3,
            "internal_thought": "Steady.",
        }
        return fb, 15, 1

    def generate_closing_summary(self, subject, seed, outcome, turn_scores):
        return {"summary": "The room responded."}, 10


@pytest.mark.parametrize("bad_seed", [
    {"mood": "tired", "secret_reason": "x", "starting_heat": 2},
    {"mood": "tired", "secret_reason": "x", "starting_heat": 8},
    {"mood": "tired", "secret_reason": "   ", "starting_heat": 5},
])
def test_r002_invalid_seed_emits_error_without_starting_movement_1(bad_seed: dict) -> None:
    adapter = _RecordingGeminiAdapter(bad_seed)
    events = list(run_service(ServiceInput(subject="Faith", mock_tts=True), adapter))
    names = [name for name, _ in events]
    assert names == ["error"]


def test_r002_r003_r004_seven_turn_service_withholds_secret_and_pushes_observable_cues() -> None:
    seed = {"mood": "grieving", "secret_reason": "SECRET_BACKSTORY_XYZ", "starting_heat": 5}
    feedbacks = [
        {"implicit_cues": ["EYES_ROLLING"], "substance_score": 3, "resonance_score": 3, "internal_thought": "Skeptical"},
        {"implicit_cues": ["HANDS_RAISED"], "explicit_call": "Preach!", "callout_voice": "male", "substance_score": 4, "resonance_score": 4, "internal_thought": "Moved"},
    ]
    adapter = _RecordingGeminiAdapter(seed, feedbacks)
    events = list(run_service(ServiceInput(subject="Walking by faith", mock_tts=True), adapter))
    names = [name for name, _ in events]
    assert names.count("preacher_movement") == 7
    assert names.count("congregation_feedback") == 7
    assert events[-1] == ("service_ended", {"outcome": "completed"})
    assert [c["closing_mode"] for c in adapter.preacher_calls] == ["none"] * 6 + ["final_movement"]
    assert adapter.preacher_calls[1]["last_feedback"] == {"implicit_cues": ["EYES_ROLLING"], "explicit_call": None}
    assert adapter.preacher_calls[2]["last_feedback"] == {"implicit_cues": ["HANDS_RAISED"], "explicit_call": "Preach!"}
    pre_reveal = [e for e in events if e[0] != "service_reveal"]
    serialized = repr(pre_reveal) + repr(adapter.preacher_calls)
    assert "SECRET_BACKSTORY_XYZ" not in serialized and "grieving" not in serialized


@pytest.mark.parametrize("heat,substance,resonance,expected", [
    (5, 5, 5, 7),
    (5, 4, 4, 6),
    (8, 2, 5, 8),
    (8, 1, 5, 8),
    (5, 1, 1, 3),
    (1, 1, 1, 1),
    (9, 5, 5, 10),
])
def test_r005_compute_heat_index_and_low_substance_gate(heat: int, substance: int, resonance: int, expected: int) -> None:
    assert compute_heat_index(heat, substance, resonance) == expected


@pytest.mark.parametrize("bad_feedback", [
    {"implicit_cues": [], "substance_score": 3, "resonance_score": 3, "internal_thought": "ok"},
    {"implicit_cues": ["NODDING_SLOWLY"], "substance_score": 6, "resonance_score": 3, "internal_thought": "ok"},
    {"implicit_cues": ["UNKNOWN_CUE"], "substance_score": 3, "resonance_score": 3, "internal_thought": "ok"},
    {"implicit_cues": ["NODDING_SLOWLY"], "explicit_call": "one two three four five six", "callout_voice": "male", "substance_score": 3, "resonance_score": 3, "internal_thought": "ok"},
])
def test_r005_invalid_congregation_feedback_emits_error(bad_feedback: dict) -> None:
    adapter = _RecordingGeminiAdapter({"mood": "open", "secret_reason": "Good week", "starting_heat": 5}, [bad_feedback])
    events = list(run_service(ServiceInput(subject="Faith", mock_tts=True), adapter))
    names = [name for name, _ in events]
    assert "error" in names
    assert "congregation_feedback" not in names
