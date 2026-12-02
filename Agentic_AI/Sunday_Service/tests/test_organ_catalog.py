from pathlib import Path

import pytest

from app.models import ORGAN_CATALOG, ServiceInput
from app.orchestrator import run_service

AUDIO_DIR = Path(__file__).resolve().parent.parent / "static" / "audio"


class _OrganAdapter:
    def __init__(self, cues: list[str], starting_heat: int = 5, score: tuple[int, int] = (3, 3)) -> None:
        self.cues = cues
        self.starting_heat = starting_heat
        self.score = score

    def generate_seed(self, subject: str) -> tuple[dict, int]:
        return {"mood": "expectant", "secret_reason": "Midweek hope.", "starting_heat": self.starting_heat}, 10

    def generate_preacher_movement(self, subject, movement, prior_movements, last_feedback, closing_mode):
        cue = self.cues[movement - 1] if movement - 1 < len(self.cues) else "none"
        return {
            "vocal_direction": "Measured",
            "spoken_text": f"Movement {movement} on {subject}.",
            "organ_cue": cue,
        }, 20, int(cue != "none")

    def evaluate_movement(self, subject, seed, movement, preacher_movement, current_heat):
        return {
            "implicit_cues": ["NODDING_SLOWLY"],
            "substance_score": self.score[0],
            "resonance_score": self.score[1],
            "internal_thought": "Listening.",
        }, 15, 1

    def generate_closing_summary(self, subject, seed, outcome, turn_scores):
        return {"summary": "Closed well."}, 10


@pytest.mark.parametrize("cue,expected_mode", [
    ("solemn_bed", "bed"),
    ("joyful_bed", "bed"),
    ("reflective_stab", "stab"),
    ("building", "stab"),
])
def test_r008_valid_organ_cues_emit_catalog_mode_and_asset(cue: str, expected_mode: str) -> None:
    for asset in [*ORGAN_CATALOG.keys(), "shout"]:
        assert (AUDIO_DIR / f"{asset}.mp3").is_file()
    events = list(run_service(ServiceInput(subject="Grace", mock_tts=True), _OrganAdapter([cue])))
    organ_events = [p for name, p in events if name == "organ_cue"]
    preacher = [p for name, p in events if name == "preacher_movement"]
    assert organ_events == [{"movement": 1, "cue": cue, "mode": expected_mode, "src": f"/static/audio/{cue}.mp3", "active_bed": cue if expected_mode == "bed" else "none"}]
    assert preacher[0]["organ_cue"] == cue
    assert events[-3][1]["tool_calls"] == 8


@pytest.mark.parametrize("bad_cue", ["unknown_horn", "shout", "guitar_solo"])
def test_r008_unknown_organ_cue_rejected_and_preserves_active_state(bad_cue: str) -> None:
    events = list(run_service(ServiceInput(subject="Grace", mock_tts=True), _OrganAdapter(["solemn_bed", bad_cue])))
    organ_events = [p for name, p in events if name == "organ_cue"]
    preacher = [p for name, p in events if name == "preacher_movement"]
    assert len(organ_events) == 2
    assert bad_cue in organ_events[1]["error"]
    assert organ_events[1]["cue"] == "solemn_bed" and organ_events[1]["active_bed"] == "solemn_bed"
    assert preacher[1]["organ_cue"] == "none"
    assert events[-1] == ("service_ended", {"outcome": "completed"})


def test_r007_r008_shout_trigger_includes_shout_audio_asset() -> None:
    events = list(run_service(ServiceInput(subject="Grace", mock_tts=True), _OrganAdapter(["joyful_bed"], starting_heat=7, score=(5, 5))))
    shout_events = [p for name, p in events if name == "shout_triggered"]
    assert shout_events == [{"movement": 1, "heat_index": 9, "cue": "shout", "src": "/static/audio/shout.mp3"}]
