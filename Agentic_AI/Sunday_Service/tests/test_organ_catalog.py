from pathlib import Path

import pytest

from app.models import ORGAN_CATALOG, ServiceInput
from app.orchestrator import run_service
from tests.conftest import FakeGeminiAdapter

AUDIO_DIR = Path(__file__).resolve().parent.parent / "static" / "audio"


@pytest.mark.parametrize("cue,expected_mode", [
    ("solemn_bed", "bed"),
    ("joyful_bed", "bed"),
    ("reflective_stab", "stab"),
    ("building", "stab"),
])
def test_r008_valid_organ_cues_emit_catalog_mode_and_asset(cue: str, expected_mode: str) -> None:
    for asset in [*ORGAN_CATALOG.keys(), "shout"]:
        assert (AUDIO_DIR / f"{asset}.mp3").is_file()
    events = list(run_service(ServiceInput(subject="Grace", mock_tts=True), FakeGeminiAdapter(cues=[cue])))
    organ_events = [p for name, p in events if name == "organ_cue"]
    preacher = [p for name, p in events if name == "preacher_movement"]
    assert organ_events == [{"movement": 1, "cue": cue, "mode": expected_mode, "src": f"/static/audio/{cue}.mp3", "active_bed": cue if expected_mode == "bed" else "none"}]
    assert preacher[0]["organ_cue"] == cue
    assert events[-3][1]["tool_calls"] == 8


@pytest.mark.parametrize("bad_cue", ["unknown_horn", "shout", "guitar_solo"])
def test_r008_unknown_organ_cue_rejected_and_preserves_active_state(bad_cue: str) -> None:
    events = list(run_service(ServiceInput(subject="Grace", mock_tts=True), FakeGeminiAdapter(cues=["solemn_bed", bad_cue])))
    organ_events = [p for name, p in events if name == "organ_cue"]
    preacher = [p for name, p in events if name == "preacher_movement"]
    assert len(organ_events) == 2
    assert bad_cue in organ_events[1]["error"]
    assert organ_events[1]["cue"] == "solemn_bed" and organ_events[1]["active_bed"] == "solemn_bed"
    assert preacher[1]["organ_cue"] == "none"
    assert events[-1] == ("service_ended", {"outcome": "completed"})


def test_r007_r008_shout_trigger_includes_shout_audio_asset() -> None:
    adapter = FakeGeminiAdapter(cues=["joyful_bed"], starting_heat=7, scores=[(5, 5)])
    events = list(run_service(ServiceInput(subject="Grace", mock_tts=True), adapter))
    shout_events = [p for name, p in events if name == "shout_triggered"]
    assert shout_events == [{"movement": 1, "heat_index": 9, "cue": "shout", "src": "/static/audio/shout.mp3"}]
